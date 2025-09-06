#-----------------------------------------------------------------------------
#  Copyright (C) 2019 Alberto Sottile
#
#  Distributed under the terms of the 3-clause BSD License.
#
#  Updated and minor issues fixed 2025 by EscapedShadows
#-----------------------------------------------------------------------------

"""
Explanation:

The original code works fine but is long and hard to read (typical Microsoft style). 
In this version, the listener has been replaced with a simple polling loop that 
requeries the theme every interval. This will be updated later if needed.
"""

from winreg import HKEY_CURRENT_USER, QueryValueEx, OpenKey
import time

def theme():
    # Detect Windows dark mode using the registry.
    # Added in Windows 10 build 14393+ (Anniversary Update).
    try:
        key = OpenKey(HKEY_CURRENT_USER, 
                      r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
        subkey = QueryValueEx(key, "AppsUseLightTheme")[0]
    except FileNotFoundError:
        # Headless Windows instances (e.g., GitHub Actions or Docker) may not have this key.
        # Default to light mode to prevent errors.
        return "Light"
    return "Light" if subkey == 1 else "Dark"

def isDark():
    t = theme()
    return t == "Dark"

def isLight():
    t = theme()
    return t == "Light"

def listener(callback, interval=0.5):
    # Simple polling loop that calls `callback` when the theme changes.
    last = theme()
    while True:
        time.sleep(interval)
        current = theme()
        if current != last:
            last = current
            callback(current)