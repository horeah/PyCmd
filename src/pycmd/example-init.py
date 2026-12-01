#
# Example init.py for documentation purposes
#
# Use this file as a template/example for creating an
# initialization/configuration script for PyCmd. Scripts are loaded and applied
# based on the following rules:
#
#  * If present, an init.py script in PyCmd's installation directory is
#    automatically executed and defines "global" (system-wide) settings
#
#  * If present, an init.py script in %APPDATA%\PyCmd is automatically executed
#    and defines "user" settings, possibly overriding the "global" ones
#
#  * An additional .py script can be specified using the '-i' switch on the
#    command line to define settings custom to a PyCmd session (possibly
#    overriding the "global" and "user" ones)
#
# This file lists all the configuration options supported by PyCmd, together
# with default values, explanations and various advice. 
#


# An important thing to have in mind: this is a regular Python script that gets
# executed in PyCmd's Python context; therefore, you can do virtually anything
# you want here, like play a song, format your hard-disk or show some custom
# greeting:
print('\n***  Hi, there!  ***')

# pycmd_public is a collection of public functions, constants and objects that
# PyCmd "exports" for use within init.py files; you can safely rely on these
# being maintained throughout following versions. The documentation for this module
# can be found in pycmd_public.html.
#
# Note that importing symbols from pycmd_public is optional, as PyCmd automatically
# makes them available within the init.py files; still, having them explicitly
# imported might help you get coding assistance from your Python environment
from pycmd.pycmd_public import appearance, behavior, abbrev_path        # Redundant

# Color configuration is performed by including color specification sequences
# (defined by pycmd_public.color) in your strings, similarly to the ANSI escape
# sequences.
#
# "absolute" color specifications will result in the same color being used no
# matter the current color; some examples are color.Fore.YELLOW, color.Fore.SET_RED,
# color.Back.CLEAR_BRIGHT.
#
# "relative" color options define the color to use in terms of the current color;
# examples: color.Fore.TOGGLE_RED, color.Fore.TOGGLE_BRIGHT.
#
# You will notice that relative specifications are preferred in the default
# settings -- this is in order to make PyCmd work reasonably on any console color
# scheme. The absolute specs are clearer and easier to use, though, you can go
# probably go with them for your customizations.
#
# The console's default color attributes are available as color.Fore.DEFAULT and
# color.Back.DEFAULT.
from pycmd.pycmd_public import color        # Redundant

# The color of the regular user text (relative to the console's default)
#
# Note that this defines only the attributes of the user-typed text, *not* the
# default attributes of the console (i.e. the console's background or the output
# of the executed commands); use the console configuration dialog to change those.
#
# The default value is the console's default:
#    appearance.colors.text = ''
appearance.colors.text = ''

# The color of the prompt (relative to the console's default); note that you can
# always override this if you define a custom prompt function -- see below
#
# The default value inverts the brightness (to make it stand out it from  regular
# console text):
#    appearance.colors.prompt = color.Fore.TOGGLE_BRIGHT
appearance.colors.prompt = color.Fore.TOGGLE_BRIGHT

# The color of text selected for copy/cut operations (relative to the regular
# user text as configured above)
#
# The default value inverts the background and the foreground
#    appearance.colors.selection = (color.Fore.TOGGLE_RED +
#                               color.Fore.TOGGLE_GREEN +
#                               color.Fore.TOGGLE_BLUE +
#                               color.Back.TOGGLE_RED +
#                               color.Back.TOGGLE_GREEN +
#                               color.Back.TOGGLE_BLUE)
appearance.colors.selection = (color.Fore.TOGGLE_RED +
                               color.Fore.TOGGLE_GREEN +
                               color.Fore.TOGGLE_BLUE +
                               color.Back.TOGGLE_RED +
                               color.Back.TOGGLE_GREEN +
                               color.Back.TOGGLE_BLUE)

# The color of the current search filter during a history search (relative to the
# regular user text as configured above)
#
# The default is to highlight the filter by altering both background and the
# foreground:
#   appearance.colors.search_filter = (color.Back.TOGGLE_RED +
#                                      color.Back.TOGGLE_BLUE +
#                                      color.Fore.TOGGLE_BRIGHT)
appearance.colors.search_filter = (color.Back.TOGGLE_RED +
                                   color.Back.TOGGLE_BLUE +
                                   color.Fore.TOGGLE_BRIGHT)

# The color of the matched substring(s) when displaying completion alternatives
# (relative to the console's default color)
#
# The default value highlights the matched substrings by toggling their RED bit:
#    appearance.colors.completion_match = color.Fore.TOGGLE_RED
appearance.colors.completion_match = color.Fore.TOGGLE_RED

# The color of the current directory in the directory history listing (relative to
# the console's default color)
#
# The default is to obtain an "inverted" effect by toggling the brightness of the
# foreground and background:
#    appearance.colors.dir_history_selection = (color.Fore.TOGGLE_BRIGHT +
#                                               color.Back.TOGGLE_BRIGHT)
appearance.colors.dir_history_selection = (color.Fore.TOGGLE_BRIGHT +
                                           color.Back.TOGGLE_BRIGHT)

# The color of the auto-suggestion text (relative to the console's default color)
#
# The default value use the background color with the brightness toggled to achieve
# a "dimmed" color efect:
#    appearance.colors.suggestion = (color.back_to_fore(color.Back.DEFAULT) +
#                                    color.Fore.TOGGLE_BRIGHT)
appearance.colors.suggestion = (color.back_to_fore(color.Back.DEFAULT) +
                                color.Fore.TOGGLE_BRIGHT)

# Define a custom prompt function.
#
# This is called by PyCmd whenever a prompt is to be displayed. It should return
# a string to be shown as a prompt.
#
# Before the returned string is printed, the text color is set to
# appearance.colors.prompt; but you can always alter it or add more complex
# coloring by embedding color specifications in the returned string (like we do
# in our example git_prompt.)
#
# The default is a "universal" prompt that atomatically selects between the
# following predefined prompts:
#   * appearance.simple_prompt (by default returns the abbreviated path + the ERRORLEVEL)
#   * appearance.git_prompt (returns condensed git status info + simple_prompt)
#   * appearance.svn_prompt (returns svn dirty indicator + simple_prompt)
#
# You can customize this at different levels (have a look at pycmd_public.py for
# inspiration):
#  1. Replace appearance.simple_prompt, .git_prompt, .svn_prompt with custom
#     functions
#  2. Replace the "top-level" appearance.prompt with a custom function
appearance.prompt = universal_prompt


# Make PyCmd be "quiet", i.e. skip its welcome and goodbye messages
#
# Note that even if this is set to True, you can still override it using the
# '-q' (quiet) flag on the command line.
#
# The default is False, i.e. the splash messages are shown:
#       behavior.quiet_mode = False
behavior.quiet_mode = False


# Change the way PyCmd handles Tab-completion
#
# Accepted values:
#   'zsh' (default): display completions below prompt
#   'bash': display completions, then redisplay prompt
#
behavior.completion_mode = 'zsh'


# Specify a "chat" template object to be used for the chat mode
# 
# You can either:
#  1. Directly use chatlas (bundled with PyCmd) and create a chatlas.Chat 
#     instance based on your provider; this works nicely if you have an API
#     key, or you run a local model
#
#           import chatlas
#           behavior.chat.template = chatlas.ChatAuto(provider='openai', api_key='YOUR_API_KEY_HERE') 
#
#  2. Use the CLI wrappers (available in pycmd_public) to communicate with your
#     provider using a CLI interface (currently supported: claude, copilot, codex); 
#     this is suitable when you don't have an API key, but you have your provider's
#     CLI installed, configured (including login!) and present in ${PATH}.
#
#           from pycmd.pycmd_public import CopilotCliChat  # optional, imported automatically!
#           behavior.chat.template = CopilotCliChat(model='gpt-6-luna', args=('--available-tools='))
#
#  3. Create your own custom chatlas-like object. More precisely, PyCmd expects an 
#     object that has:
#         * a `chat(prompt, echo)` method
#         * a `system_prompt` attribute/property (automatically set by PyCmd, customizable 
#           via `behavior.chat.system_prompt` below).
# 
#           class MyChat:
#                 def chat(self, prompt, echo=False):
#                       return f'My system prompt is {self.system_prompt}, and your prompt is {prompt}'
#           behavior.chat.template = MyChat()
#
#  4. Leave unspecified (or set to None), in which case chat mode is disabled.
behavior.chat.template = None


# Customize the system prompt used by the chat template
#
# PyCmd sets a default system prompt (you can print it here if you want to see 
# it!) that instructs the chat model to generate shell commands based on the 
# provided description. 
# 
# You can modify or extend this prompt in order to tweak the results.
# Example:
#   behavior.chat.system_prompt += 'Make sure to always include necessary flags.\n'
behavior.chat.system_prompt = behavior.chat.system_prompt


# Remember, you can do whatever you want in this Python script!
#
# Also note that you can directly output colored text via the color
# specifications.
print('*** Enjoy ' +
      color.Fore.TOGGLE_RED + color.Fore.TOGGLE_BLUE +
      'PyCmd' +
      color.Fore.DEFAULT +
      '! ***')
