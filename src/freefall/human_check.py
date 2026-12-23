"""Fennick: a loud alert when a site asks the user to prove they are human.

Fennick never solves or clicks a CAPTCHA, "I am human" box or press-and-hold
check: the safety gate refuses a step whose target is one (safety/gate.py),
and the planner is told to wait for the user. This plays a loud sound a few
times and shows a Mac notification, so the user can step away and come
back. At most one alert a minute.

FENNICK_HUMAN_ALERT=0 turns it off. FENNICK_ALERT_SOUND picks another sound
file (default: macOS's Sosumi). FENNICK_ALERT_REPEAT: how many times (3).
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import threading
import time

HUMAN_CHECK = re.compile(
    r"\b(?:i\s*am\s+(?:a\s+)?human|i['’]?m\s+(?:a\s+)?human|(?:i['’]?m\s+|i\s+am\s+)?not\s+a\s+robot|"
    r"verify\s+(?:that\s+)?you(?:['’]re|\s+are)\s+(?:a\s+)?human|human\s+(?:verification|check)|"
    r"are\s+you\s+(?:a\s+)?human|prove\s+you(?:['’]re|\s+are)\s+(?:a\s+)?human|"
    r"confirm\s+you(?:['’]re|\s+are)\s+(?:a\s+)?human|re-?captcha|h-?captcha|captcha|press\s+(?:and|&)\s+hold)\b",
    re.I,
)
EVERY_S = 60.0
SOUND = "/System/Library/Sounds/Sosumi.aiff"
_last = 0.0
_lock = threading.Lock()


def mentions(text: str) -> bool:
    return bool(text) and bool(HUMAN_CHECK.search(text))


def alert(reason: str = "A site wants you to prove you're human.") -> bool:
    """Play the alert unless one played in the last minute. Returns True when
    it played. Never raises."""
    global _last
    if os.environ.get("FENNICK_HUMAN_ALERT", "1") == "0" or sys.platform != "darwin":
        return False
    with _lock:
        now = time.monotonic()
        if _last and now - _last < EVERY_S:
            return False
        _last = now
    try:
        sound = os.environ.get("FENNICK_ALERT_SOUND") or SOUND
        repeat = max(1, min(10, int(os.environ.get("FENNICK_ALERT_REPEAT", "3"))))
        loop = f'for i in $(seq {repeat}); do /usr/bin/afplay -v 4 "$0"; done'
        subprocess.Popen(["/bin/sh", "-c", loop, sound], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        msg = reason.replace("\\", "").replace('"', "'")[:150]
        subprocess.Popen(
            ["/usr/bin/osascript", "-e",
             f'display notification "{msg} Fennick is waiting for you." with title "Fennick needs you" sound name "Sosumi"'],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        return True
    except Exception:
        return False
