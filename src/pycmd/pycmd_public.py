"""
Public constants, objects and utilities exported by PyCmd.

These are meant to be used in `init.py` files; users can rely on them being kept
unchanged (interface-wise) throughout later versions. An `example-init.py` is 
shipped with PyCmd, with examples and explanations of how to configure PyCmd's 
behavior and appearance.
"""
from collections.abc import Callable
import os, sys, subprocess
import json
from pycmd import common, console


appearance = None
"""Top-level object for appearance settings (see class `Appearance`)"""
behavior = None
"""Top-level object for behavior settings (see class `Behavior`)"""

class Settings(object):
    """
    Generic settings class
    """
    def _sanitize(self):
        """Make sure the settings have sane values"""
        pass


class Appearance(Settings):
    """Appearance settings"""

    class ColorSettings(Settings):
        """Color-related settings"""
        def __init__(self):
            self.text: str = ''
            """Color of the typed text"""

            self.prompt: str = (color.Fore.TOGGLE_BRIGHT if sys.platform == 'win32'
                                else color.Fore.BLUE + color.Fore.SET_BRIGHT)
            """
            Color of the prompt; this gets combined with color specifications returned 
            by the prompt function (see `Appearance.prompt`)
            """

            self.selection: str = (color.Fore.TOGGLE_RED +
                                   color.Fore.TOGGLE_GREEN +
                                   color.Fore.TOGGLE_BLUE +
                              color.Back.TOGGLE_RED +
                              color.Back.TOGGLE_GREEN +
                              color.Back.TOGGLE_BLUE)
            """Color of the selection"""

            self.search_filter: str = (color.Back.TOGGLE_RED +
                                  color.Back.TOGGLE_BLUE +
                                  color.Fore.TOGGLE_BRIGHT)
            """Color of the matched substring(s) when searching the command history"""

            self.completion_match: str = color.Fore.TOGGLE_RED
            """Color of the matched substring(s) in the completion list"""

            self.dir_history_selection: str = (color.Fore.TOGGLE_BRIGHT +
                                          color.Back.TOGGLE_BRIGHT)
            """Color of the selected entry in the directory history"""

            self.suggestion: str = color.back_to_fore(color.Back.DEFAULT) + color.Fore.TOGGLE_BRIGHT
            """Color of the auto-suggested text"""

    def __init__(self):
        self.prompt: Callable[[], str] = universal_prompt
        """
        Prompt function, called every time the prompt is displayed.
        The function should return a string, with color sequences if needed. You can use 
        the predefined prompt functions (`simple_prompt`, `git_prompt`, `svn_prompt`, 
        `universal_prompt`) or define your own.
        """

        self.simple_prompt: Callable[[], str] = simple_prompt
        """Called by the universal prompt function when the current directory is not a git or svn repository"""

        self.git_prompt: Callable[[], str] = git_prompt
        """Called by the universal prompt function when the current directory is a git repository"""

        self.svn_prompt: Callable[[], str] = svn_prompt
        """Called by the universal prompt function when the current directory is an svn repository"""

        self.colors: Appearance.ColorSettings = self.ColorSettings()
        """Color settings; used for text, prompt, selection, search filter, etc."""

    def _sanitize(self):
        if not callable(self.prompt):
            print('Prompt function doesn\'t look like a callable; reverting to PyCmd\'s default prompt')
            self.prompt = simple_prompt


class Behavior(Settings):
    """Behavior settings"""

    class Chat(Settings):
        """Chat-related settings"""
        def __init__(self):
            self.template = None
            """
            Chat template object, modeled after `chatlas.Chat`; should define:
              1. a `chat(prompt, echo=None)` method (the `echo` parameter is for compatibility with 
                 Chatlas, PyCmd always passes `'none'`) 
              2. a `system_prompt` attribute/property.

            Check the Chatlas documentation, or alternatively use the CLI wrappers 
            (`CodexCliChat`, `CopilotCliChat`, `ClaudeCliChat`).
            """

            self.system_prompt = 'Translate the user request to a shell command.\n'
            """System prompt to be used by the chat mode"""

            if sys.platform == 'linux':
                self.system_prompt += 'The command is meant to be executed in a bash shell on Linux.\n'
            else:
                self.system_prompt += 'The command is meant to be executed in a Windows command prompt.\n'
            self.system_prompt += 'You are just supposed to produce the command; don\'t attempt to execute it!\n'
            self.system_prompt += 'Produce just the command, with all formatting and markdown stripped.\n'

    def __init__(self):
        self.quiet_mode: bool = False
        """
        Skip splash messages (welcome and bye).
        Can be overriden with the `-Q` command line argument
        """

        self.delayed_expansion: bool = True
        """
        Enable delayed expansion of environment variables (this is
        required for proper handling of ERRORLEVEL and should only
        be disabled for compatibility reasons.

        Can be overridden with the `-V:OFF` command line argument.
        """

        self.completion_mode: str = 'zsh'
        """Select the completion mode; currently supported: `'bash'` and `'zsh'`"""

        self.chat: Behavior.Chat = self.Chat()
        """
        Chat-related settings
        """

    def _sanitize(self):
        if not self.completion_mode in ['bash', 'zsh']:
            print('Invalid setting "' + self.completion_mode + '" for "completion_mode" -- using default "zsh"')
            self.completion_mode = 'zsh'


def abbrev_path(path = None):
    """
    Abbreviate a full path (or the current path, if None is provided) to make
    it shorter, yet still unambiguous.

    This function takes a directory path and tries to abbreviate it as much as
    possible while making sure that the resulting shortened path is not
    ambiguous: a path element is only abbreviated if its shortened form is
    unique in its directory (in other words, if a sybling would have the same
    abbreviation, the original name is kept).

    The abbreviation is performed by keeping only the first letter of each
    "word" composing a path element. "Words" are defined by CamelCase,
    underscore_separation or "whitespace separation".

    Before the abbreviation is performed, a leading home-dir is
    replaced with "~"
    """
    if not path:
        path = os.getcwd()

    if os.path.normcase(path).startswith(os.path.normcase(os.path.expanduser('~'))):
        # Replace home directory with ~
        current_dir = os.path.expanduser('~')
        path = path[len(os.path.expanduser('~')) + 1:]
        path_abbrev = '~'
    else:
        if sys.platform == 'win32':
            path = path[0].upper() + path[1:]
            current_dir = path[ : 3]
            path = path[3 : ]
            path_abbrev = current_dir[ : 2]
        else:
            path = path[1:]
            current_dir = '/'
            path_abbrev = ''

    for elem in path.split(os.sep)[ : -1]:
        elem_abbrev = common.abbrev_string(elem)
        try:
            for other in os.listdir(current_dir):
                if os.path.isdir(current_dir + os.sep + other) and common.abbrev_string(other).lower() == elem_abbrev.lower() and other.lower() != elem.lower():
                    # Found other directory with the same abbreviation
                    # In this case, we use the entire name
                    elem_abbrev = elem
                    break
        except (PermissionError, FileNotFoundError):
            # we were unable to list parent directory to check for collisions
            elem_abbrev = elem
        current_dir += os.sep + elem
        path_abbrev += os.sep + elem_abbrev

    return path_abbrev if path_abbrev == '~' and not path else path_abbrev + os.sep + path.split(os.sep)[-1]


def find_updir(name, path=None):
    """
    Look for a file/directory named "name" in a given directory and all the
    ancestor directories. 
    If no starting directory is provided, the CWD is assumed.
    """
    if not path:
        path = os.getcwd()

    found = None
    while len(path) > 3:
        if os.path.exists(os.path.join(path, name)):
            found = os.path.join(path, name)
            break
        path = os.path.dirname(path)
        
    return found


def __get_symbolic_git_name():
    """
    Try to get a nicer name for the current head.
    This will output something that might contain a name relative to a revision (including tags).
    Outputs the shortened commit hash in case it can't find anything, or empty string on error.
    """
    # weirdly enough, --always is not enough and needs --no-undefined
    stdout = subprocess.Popen("git name-rev --name-only --always --no-undefined HEAD",
                              shell=True,
                              stdout=subprocess.PIPE,
                              stderr=-1).communicate()[0].decode(sys.stdout.encoding)
    if not stdout:
        return ""
    firstLine = stdout.split("\n")[0]
    return firstLine.strip()


def simple_prompt():
    """
    Return a prompt containg the current path (abbreviated) plus the ERRORLEVEL
    of the previous command.

    This is the default PyCmd prompt. It uses the abbrev_path() function to
    obtain the shortened path and appends the ERRORLEVEL plus the typical '> '.
    """
    # When this is called, the current color is DEFAULT + appearance.colors.prompt
    if os.environ['ERRORLEVEL'] != '0' and os.environ['ERRORLEVEL'] != '141':
        # 141 is not usually an actual error, as it is returned when a
        # SIGPIPE occurs with a command whose output is piped into a
        # pager (such as less). A common example is `git log`, see
        # e.g. https://lore.kernel.org/git/YAG%2FvzctP4JwSp5x@zira.vinc17.org/
        # Note that other shells (e.g. fish) also hide this particular
        # exit value!
        errorlevel = (color.Fore.TOGGLE_BRIGHT + ':' + color.Fore.TOGGLE_BRIGHT
                      + color.Back.RED + color.Back.TOGGLE_BRIGHT
                      + color.Fore.WHITE + color.Fore.SET_BRIGHT
                      + os.environ['ERRORLEVEL']
                      + color.Back.DEFAULT + color.Fore.DEFAULT + appearance.colors.prompt)
    else:
        errorlevel = ''
    return abbrev_path() + errorlevel + '>' + color.Fore.DEFAULT + color.Back.DEFAULT + ' '


def git_prompt():
    """
    Custom prompt for git repositories.

    This prompt displays:
      * the name of the current git branch
      * "dirty" indicator 
      * count of unpushed/unpulled commits
    in addition to the typical "abbreviated current path" PyCmd prompt.

    Requires git to be present in the PATH.
    """
    # Many common modules (sys, os, subprocess, time, re, ...) are readily
    # shipped with PyCmd, you can directly import them for use in your
    # configuration script. If you need extra modules that are not bundled,
    # manipulate the sys.path so that they can be found (just make sure that the
    # version is compatible with the one used to build PyCmd -- check
    # README.txt)
    import re

    prompt = ''

    stdout = subprocess.Popen(
        'git status -b --porcelain -uno',
        shell=True,
        stdout=subprocess.PIPE,
        stderr=-1).communicate()[0].decode(sys.stdout.encoding)
    lines = stdout.split('\n')
    match_branch = re.match(r'## (.+)\.\.\.(.+)?.*', lines[0])
    if not match_branch:
        # Maybe this is not a tracking branch, fallback
        match_branch = re.match(r'## (.+)', lines[0])

    if match_branch:
        head_name = ""

        branch_name = match_branch.group(1)
        if branch_name == "HEAD (no branch)":
            # detached HEAD state, try to get a symbolic/relative name
            # (as git is invoked with --porcelain, i think it's safe to just string compare directly)
            head_name = __get_symbolic_git_name()
        if not head_name:
            head_name = branch_name

        ahead = behind = ''
        match_ahead_behind = re.match(r'## .* \[(ahead (\d+))?(, )?(behind (\d+))?\]', lines[0])
        if match_ahead_behind:
            ahead = match_ahead_behind.group(2)
            behind = match_ahead_behind.group(5)
        dirty_files = lines[1:-1]
        mark = ''
        dirty = any(line[1] in ['M', 'D'] for line in dirty_files)
        staged = any(line[0] in ['A', 'M', 'D', 'R'] for line in dirty_files)
        if dirty:
            mark = color.Fore.RED + '*'
        if staged:
            mark = color.Fore.GREEN + '*'
        ahead = '+' + ahead if ahead else ''
        behind = '-' + behind if behind else ''
        prompt += (color.Fore.YELLOW + '[' +
                   mark +
                   color.Fore.YELLOW + head_name +
                   color.Fore.GREEN + ahead +
                   color.Fore.RED + behind +
                   color.Fore.YELLOW + ']' +
                   ' ')
        
    prompt += color.Fore.DEFAULT + appearance.colors.prompt + appearance.simple_prompt()
    return prompt


def svn_prompt():
    """Custom prompt function for a SVN repository

    This prompt displays a dirty indicator if the current directory is under SVN
    control and the working copy is dirty.

    Requires svn to be present in the PATH.

    """
    import subprocess, os

    prompt = ''
    path = abbrev_path()
    stdout = subprocess.Popen('svn stat -q', shell=True,
                              stdout=subprocess.PIPE,
                              stderr=-1).communicate()[0].decode(sys.stdout.encoding)
    dirty = any(line[0] in ['M', 'A', 'D'] for line in stdout)
    prompt += color.Fore.YELLOW + '['
    if dirty:
        prompt += color.Fore.RED + '*'
    else:
        prompt += color.Fore.GREEN + '=' 
    prompt += color.Fore.YELLOW + ']' + ' '

    prompt += color.Fore.DEFAULT + appearance.colors.prompt + appearance.simple_prompt()
    return prompt


def user_at_host():
    """
    Return a colored string in the format "user@host", meant to be
    included in the prompt (on Linux, this is automatically included
    by the universal_prompt)
    """
    import getpass, platform, ctypes
    user = getpass.getuser()
    if sys.platform == 'linux':
        user_color = color.Fore.RED if os.getuid() == 0 else color.Fore.GREEN
    else:
        user_color = color.Fore.RED if ctypes.windll.shell32.IsUserAnAdmin() != 0 else color.Fore.GREEN
    host = platform.node()
    return (user_color +
            '[' + user + '@' + host + ']' +
            color.Fore.DEFAULT + color.Back.DEFAULT + appearance.colors.prompt)


def universal_prompt():
    """
    Universal prompt function

    This function selects the appropriate prompt sub-function (simple prompt,
    git prompt, svn prompt) based on the current directory.
    """
    user_host = user_at_host() + ' ' if sys.platform == 'linux'  else ''
    if find_updir('.git'):
        return user_host + appearance.git_prompt()
    elif find_updir('.svn'):
        return user_host + appearance.svn_prompt()
    else:
        return user_host + appearance.simple_prompt()


def _exception_with_stderr(func):
    """Turn ProcessCallException failures into RuntimeError messages with stderr."""
    import functools

    @functools.wraps(func)
    def wrapped(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except subprocess.CalledProcessError as exception:
            raise RuntimeError(f'Calling `{exception.cmd[0]}` failed:\n{exception.stdout}\n{exception.stderr}') from exception

    return wrapped


class CodexCliChat():
    """Use the codex CLI to translate user prompts into shell commands"""
    def __init__(self, *, model=None, args=()):
        self._model = model
        self._args = args

    @_exception_with_stderr
    def chat(self, prompt, echo=None):
        system_prompt_oneline = self.system_prompt.replace('\n', ' ')  # The prompt set by PyCmd might be multiline
        result = subprocess.run([
            'codex',
            *([f'--model={self._model}'] if self._model else []),
            'exec',
            '--ephemeral',
            '--json',
            '--skip-git-repo-check',
            *self._args,
            f'"{system_prompt_oneline}. {prompt}"'
        ], capture_output=True, text=True, encoding='utf-8', check=True)
        for line in result.stdout.splitlines():
            match json.loads(line):
                case {"type": "item.completed", "item": {"type": "agent_message", "text": text}}:
                    return text.strip()
        raise RuntimeError(f"Unable to extract response from codex output:\n{result.stdout}")

class CopilotCliChat:
    """Use the copilot CLI to translate user prompts into shell commands"""
    def __init__(self, *, model=None, args=()):
        self._model = model
        self._args = args

    @_exception_with_stderr
    def chat(self, prompt, echo=None):
        system_prompt_oneline = self.system_prompt.replace('\n', ' ')  # The prompt set by PyCmd might be multiline
        result = subprocess.run([
            'copilot',
            '--silent',
            '--sync-session=off',
            *([f'--model={self._model}'] if self._model else []),
            *self._args,
            f'--prompt="{system_prompt_oneline}. {prompt}"'
        ], capture_output=True, text=True, encoding='utf-8', check=True)
        return result.stdout.strip()

class ClaudeCliChat:
    """Use the claude CLI to translate user prompts into shell commands"""
    def __init__(self, *, model=None, args=()):
        self._model = model
        self._args = args

    @_exception_with_stderr
    def chat(self, prompt, echo='none'):
        system_prompt_oneline = self.system_prompt.replace('\n', ' ')  # The prompt set by PyCmd might be multiline
        result = subprocess.run([
            'claude',
            *([f'--model={self._model}'] if self._model else []),
            '--print',
            '--no-session-persistence',
            *self._args,
            f'--system-prompt="{system_prompt_oneline}"',
            f'"{prompt}"'
        ], capture_output=True, text=True, encoding='utf-8', check=True)
        return result.stdout.strip()


class color(object):
    """
    Constants for color manipulation within PyCmd.

    These constants are similar to ANSI escape sequences, only more powerful in
    the sense that they support setting, resetting and toggling of individual R,
    G, B components
    """

    class Fore(object):
        """Color constants for the foreground"""

        # For individually setting a RGB field
        SET_RED = chr(27) + 'FSR'
        SET_GREEN = chr(27) + 'FSG'
        SET_BLUE = chr(27) + 'FSB'
        SET_BRIGHT = chr(27) +'FSX'

        # For individually clearing a RGB field
        CLEAR_RED = chr(27) + 'FCR'
        CLEAR_GREEN = chr(27) + 'FCG'
        CLEAR_BLUE = chr(27) + 'FCB'
        CLEAR_BRIGHT = chr(27) + 'FCX'

        # For individually toggling a RGB field
        TOGGLE_RED = chr(27) + 'FTR'
        TOGGLE_GREEN = chr(27) + 'FTG'
        TOGGLE_BLUE = chr(27) + 'FTB'
        TOGGLE_BRIGHT = chr(27) + 'FTX'


        # Standard colors defined as combinations of the RGB constants
        BLACK = CLEAR_RED + CLEAR_GREEN + CLEAR_BLUE
        RED = SET_RED + CLEAR_GREEN + CLEAR_BLUE
        GREEN = CLEAR_RED + SET_GREEN + CLEAR_BLUE
        YELLOW = SET_RED + SET_GREEN + CLEAR_BLUE
        BLUE = CLEAR_RED + CLEAR_GREEN + SET_BLUE
        MAGENTA = SET_RED + CLEAR_GREEN + SET_BLUE
        CYAN = CLEAR_RED + SET_GREEN + SET_BLUE
        WHITE = SET_RED + SET_GREEN + SET_BLUE

        # Default terminal color
        DEFAULT = console.get_current_foreground()


    class Back(object):
        """Color constants for the background"""

        # For individually setting a RGB field
        SET_RED = chr(27) + 'BSR'
        SET_GREEN = chr(27) + 'BSG'
        SET_BLUE = chr(27) + 'BSB'
        SET_BRIGHT = chr(27) +'BSX'

        # For individually clearing a RGB field
        CLEAR_RED = chr(27) + 'BCR'
        CLEAR_GREEN = chr(27) + 'BCG'
        CLEAR_BLUE = chr(27) + 'BCB'
        CLEAR_BRIGHT = chr(27) + 'BCX'

        # For individually toggling a RGB field
        TOGGLE_RED = chr(27) + 'BTR'
        TOGGLE_GREEN = chr(27) + 'BTG'
        TOGGLE_BLUE = chr(27) + 'BTB'
        TOGGLE_BRIGHT = chr(27) + 'BTX'

        # Standard colors defined as combinations of the RGB constants
        BLACK = CLEAR_RED + CLEAR_GREEN + CLEAR_BLUE
        RED = SET_RED + CLEAR_GREEN + CLEAR_BLUE
        GREEN = CLEAR_RED + SET_GREEN + CLEAR_BLUE
        YELLOW = SET_RED + SET_GREEN + CLEAR_BLUE
        BLUE = CLEAR_RED + CLEAR_GREEN + SET_BLUE
        MAGENTA = SET_RED + CLEAR_GREEN + SET_BLUE
        CYAN = CLEAR_RED + SET_GREEN + SET_BLUE
        WHITE = SET_RED + SET_GREEN + SET_BLUE

        # Default terminal color
        DEFAULT = console.get_current_background()

    @staticmethod
    def update():
        """
        Update the current values of the DEFAULT color constant -- we have
        to adapt these since they might change (e.g. with the "color"
        command).
        """
        color.Back.DEFAULT = console.get_current_background()
        color.Fore.DEFAULT = console.get_current_foreground()

    @staticmethod
    def back_to_fore(other):
        """
        Convert a background color sequence the same color for foreground.
        """
        return other.replace(chr(27) + 'B', chr(27) + 'F')


# Initialize global configuration instances with default values
#
# These objects are directly manipulated by the init.py files, executed via
# apply_settings(). Then, they are directly used by PyCmd.py to get the current
# configuration settings
appearance = Appearance()
behavior = Behavior()
