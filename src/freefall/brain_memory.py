"""Fennick: a memory that lasts between tasks and restarts.

Kept by the brain in ~/.fennick/brain-memory.json (folder 0700, file 0600),
on this Mac only. It holds what the user told Fennick to remember and the
user's recent tasks with how they ended, and goes into the planner prompt
of every task, fenced as untrusted data like the app's own memory.

Say "remember ..." (anywhere in the sentence), "from now on ...", "I
prefer ...", "always ..." or "never ..." to add a fact; "forget ..." drops
the facts that mention it and "forget everything" clears it all. Anything
that looks like a password, key, code or card number is never kept.
FENNICK_MEMORY=0 turns it off; FENNICK_MEMORY_FILE moves the file.
"""

from __future__ import annotations

import json
import os
import re
import threading
import time
from pathlib import Path

MAX_FACTS = 40
MAX_TASKS = 20
MAX_CHARS = 300
MAX_CONTEXT = 1200

_lock = threading.Lock()

WAKE = re.compile(r"^\s*(?:(?:hey|hi|ok(?:ay)?|yo)\s*,?\s+)?(?:fennick|fennec|fenix|phoenix)\b[\s,.:!-]*", re.I)
POLITE = re.compile(r"^\s*(?:please|can you|could you|would you)\s*,?\s*", re.I)
FACT = [
    re.compile(r"\b(?:please\s+)?remember(?:\s+that)?\s*[:,]?\s+(?P<f>.+)", re.I),
    re.compile(r"\bdon'?t forget(?:\s+that)?\s*[:,]?\s+(?P<f>.+)", re.I),
    re.compile(r"\bkeep in mind(?:\s+that)?\s*[:,]?\s+(?P<f>.+)", re.I),
    re.compile(r"\b(?P<f>from now on\b.+)", re.I),
    re.compile(r"^(?P<f>(?:i prefer|i always|i never|i like|i want|i use|i wear|my name is|call me|always|never)\b.+)", re.I),
]
FORGET_ALL = re.compile(r"\bforget (?:everything|it all|all of it|all that)\b", re.I)
FORGET = re.compile(r"\bforget(?:\s+that)?\s+(?:about\s+)?(?P<f>.+)", re.I)
SECRET_WORDS = re.compile(r"\b(password|passcode|pin|api key|secret|token|security code|cvv|social security|ssn)\b", re.I)
LONG_DIGITS = re.compile(r"\d[\d\s-]{9,}\d")


def enabled() -> bool:
    return os.environ.get("FENNICK_MEMORY", "1") != "0"


def path() -> Path:
    p = os.environ.get("FENNICK_MEMORY_FILE")
    return Path(p).expanduser() if p else Path.home() / ".fennick" / "brain-memory.json"


def _clean(text: str) -> str | None:
    t = " ".join(str(text).split()).strip(" .,;:!?\"'")
    if not t or SECRET_WORDS.search(t) or LONG_DIGITS.search(t):
        return None
    words = [w for w in t.split() if not (len(w) >= 20 and re.search(r"\d", w) and re.search(r"[A-Za-z]", w))]
    t = " ".join(words)
    return t[:MAX_CHARS] or None


def _strip(text: str) -> str:
    t = WAKE.sub("", text or "")
    return POLITE.sub("", t).strip()


def _load() -> dict:
    try:
        d = json.loads(path().read_text())
        if isinstance(d, dict):
            return {"facts": list(d.get("facts") or []), "tasks": list(d.get("tasks") or [])}
    except Exception:
        pass
    return {"facts": [], "tasks": []}


def _save(d: dict) -> None:
    p = path()
    p.parent.mkdir(parents=True, exist_ok=True)
    os.chmod(p.parent, 0o700)
    tmp = p.with_suffix(".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(d, f, indent=1)
    os.replace(tmp, p)


def fact_in(text: str) -> str | None:
    """The fact a request asks Fennick to remember, or None."""
    t = _strip(text)
    for rx in FACT:
        if m := rx.search(t):
            return _clean(m.group("f"))
    return None


def explicit(text: str) -> bool:
    """The user plainly asked to remember or forget something."""
    t = _strip(text)
    return bool(FACT[0].search(t) or FACT[1].search(t) or FORGET.search(t))


def heard(text: str) -> str | None:
    """Called with every request the user starts. Saves a fact or applies a
    forget; returns what changed, in words, or None."""
    if not enabled():
        return None
    t = _strip(text)
    with _lock:
        d = _load()
        if FORGET_ALL.search(t):
            _save({"facts": [], "tasks": []})
            return "forgot everything"
        if (m := FORGET.search(t)) and not FACT[0].search(t):
            words = {w for w in re.findall(r"\w+", m.group("f").lower()) if len(w) > 2}
            keep = [f for f in d["facts"] if not words or not words & set(re.findall(r"\w+", f["text"].lower()))]
            if len(keep) != len(d["facts"]):
                d["facts"] = keep
                _save(d)
                return "forgot"
            return None
        fact = fact_in(text)
        if not fact:
            return None
        d["facts"] = [f for f in d["facts"] if f.get("text", "").lower() != fact.lower()]
        d["facts"].insert(0, {"text": fact, "at": time.strftime("%Y-%m-%d")})
        del d["facts"][MAX_FACTS:]
        _save(d)
        return fact


def finished(asked: str, outcome: str) -> None:
    """Record a task the user started and how it ended."""
    if not enabled():
        return
    a, o = _clean(asked), _clean(outcome) or ""
    if not a:
        return
    with _lock:
        d = _load()
        d["tasks"].insert(0, {"asked": a, "result": o, "at": time.strftime("%Y-%m-%d %H:%M")})
        del d["tasks"][MAX_TASKS:]
        _save(d)


def context() -> str:
    """The memory as plain lines for the planner, newest first, capped."""
    if not enabled():
        return ""
    d = _load()
    lines = []
    if d["facts"]:
        lines.append("Things the user told Fennick to remember (newest first):")
        lines += [f"- {f.get('text', '')}" for f in d["facts"]]
    if d["tasks"]:
        lines.append("The user's recent tasks and how they ended (newest first):")
        lines += [f"- {t.get('at', '')[:10]}: asked {t.get('asked', '')[:120]!r}; result: {t.get('result', '')[:120]}"
                  for t in d["tasks"][:8]]
    return "\n".join(lines)[:MAX_CONTEXT]
