#-----------------------------------------------------------------------------
#  Copyright (C) 2019 Alberto Sottile
#
#  Distributed under the terms of the 3-clause BSD License.
#
#  Updated and minor issues fixed 2025 by EscapedShadows
#-----------------------------------------------------------------------------

"""
This version of darkdetect is not usable for macOS nor for real-time listeners on Windows. 
It's a quick fix I threw together in about half an hour.
"""

__version__ = "0.9.0"

import sys
import platform

# ----------------------------
# Platform module selection
# ----------------------------
if sys.platform == "darwin":
    # I might implement MacOS later.
    from ._fallback import *

elif sys.platform == "win32":
    # Only support Windows 10 build 14393+ (Anniversary Update) or higher.
    # Required because system-wide dark mode APIs were introduced in that build.
    if platform.release().isdigit() and int(platform.release()) >= 10:
        try:
            win_build = int(platform.version().split(".")[2])
        except (IndexError, ValueError):
            win_build = 0
        if win_build >= 14393:
            from ._windows_detect import *
        else:
            from ._fallback import *
    else:
        from ._fallback import *

elif sys.platform == "linux":
    from ._linux_detect import *

else:
    from ._fallback import *

# ----------------------------
# Clean up namespace
# ----------------------------
del sys, platform