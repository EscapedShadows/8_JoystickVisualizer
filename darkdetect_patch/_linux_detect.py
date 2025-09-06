#-----------------------------------------------------------------------------
#  Copyright (C) 2019 Alberto Sottile
#
#  Distributed under the terms of the 3-clause BSD License.
#
#  Updated and minor issues fixed 2025 by EscapedShadows
#-----------------------------------------------------------------------------

"""
Explanation:

The original darkdetect code usually works fine, but some users (including myself)
encountered issues with color detection on Linux.

Original behavior:

- darkdetect runs two gsettings commands:
    1. "gsettings get org.gnome.desktop.interface color-scheme"
    2. "gsettings get org.gnome.desktop.interface gtk-theme"
- It takes the first non-empty output as the theme.
- If the first command returns something non-empty, it assumes that result is correct
  without additional checks.

Problem observed:

- On my system, the first command returns 'default', which is non-empty.
- darkdetect does not find '-dark' in 'default', so it assumes light mode.
- However, the second command returns 'Mint-Y-Dark', which clearly indicates dark mode.
- As a result, darkdetect fails to reliably detect dark mode.

Solution implemented:

- Both commands are now always run.
- If the first command returns 'default', we rely more
  on the second command ('gtk-theme') to determine dark mode accurately.
"""

import subprocess

def theme():
    try:
        # Capture color-scheme
        cs_out = subprocess.run(
            ["gsettings", "get", "org.gnome.desktop.interface", "color-scheme"],
            capture_output=True, text=True
        )
        cs_stdout = cs_out.stdout.lower().strip()

        # Capture gtk-theme
        gt_out = subprocess.run(
            ["gsettings", "get", "org.gnome.desktop.interface", "gtk-theme"],
            capture_output=True, text=True
        )
        gt_stdout = gt_out.stdout.lower().strip()
        
        # Check if both return the same thing
        # Do NOT remove the start and end quote, its irrelevant and may lead to detection breaking on weird system settings
    except Exception:
        return "Light"
    
    if "-dark" in gt_stdout or "-dark" in cs_stdout:
        return "Dark"
    return "Light"
    
def isDark():
    return theme() == "Dark"

def isLight():
    return theme() == "Light"

# Listener remains unpatched for now, should work fine without any patch
def listener(callback):
    with subprocess.Popen(
        ('gsettings', 'monitor', 'org.gnome.desktop.interface', 'gtk-theme'),
        stdout=subprocess.PIPE,
        universal_newlines=True,
    ) as p:
        for line in p.stdout:
            callback('Dark' if '-dark' in line.strip().removeprefix("gtk-theme: '").removesuffix("'").lower() else 'Light')