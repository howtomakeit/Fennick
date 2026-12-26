"""Fennick: a cheaper model for routine steps, the picked model when needed.

When the picked planner is a large Claude model (Sonnet or Opus, through
OpenRouter or Anthropic), each task starts on the same family's Haiku, which
costs about a third as much and scored the same as the bigger planners on
Freefall's own benchmark (model_picks.json). The task moves to the picked
model for the rest of its run as soon as anything looks hard:

- the task reaches its 6th planning turn,
- the last turn's feedback reports a failed, refused or rejected line, a
  reply with no valid lines, or a screen that changed unexpectedly,
- the cheaper model errors or returns nothing.

FENNICK_HELPER_MODEL picks the cheaper model (a full spec such as
openrouter:anthropic/claude-haiku-5.5); FENNICK_HELPER_MODEL=off always uses
the picked model.
"""

from __future__ import annotations

import os
import re
from typing import AsyncIterator, Sequence

ESCALATE_TURN = 6
TROUBLE = re.compile(
    r"\b(failed|rejected|refused|not confirmed|denied|no valid command|not found|lost in transit|"
    r"changed unexpectedly|re-plan|stuck|repeat|did not run|blocked|outside the screenshot)\b",
    re.I,
)
HELPERS = {
    "openrouter": "openrouter:anthropic/claude-haiku-5.5",
    "anthropic": "anthropic:claude-haiku-5-5",
}


def helper_spec(spec: str) -> str | None:
    """The cheaper planner for `spec`, or None when it should run as is."""
    env = os.environ.get("FENNICK_HELPER_MODEL", "").strip()
    if env.lower() in ("off", "0", "none", "no"):
        return None
    vendor, _, model = spec.partition(":")
    m = model.lower()
    if not any(big in m for big in ("sonnet", "opus")):
        return None
    if env:
        return env
    return HELPERS.get(vendor)


class TieredProvider:
    """Looks like one provider to the brain loop."""

    def __init__(self, main, helper):
        self.main, self.helper = main, helper
        self.escalated = False
        self.active = helper

    def __getattr__(self, name):
        # Everything else (capabilities, coordinate_space, ...) is the main model's.
        return getattr(self.main, name)

    @property
    def name(self):
        return self.active.name

    @property
    def timing(self):
        return getattr(self.active, "timing", None)

    def pick(self, turn: int, feedback: Sequence[str]) -> None:
        """Called by the loop before each planning turn."""
        if not self.escalated and (turn >= ESCALATE_TURN or any(TROUBLE.search(f) for f in feedback)):
            self.escalated = True
        self.active = self.main if self.escalated else self.helper

    async def stream(self, messages, *, images=(), tools=(), max_tokens: int = 800) -> AsyncIterator[str]:
        if self.active is self.main:
            async for t in self.main.stream(messages, images=images, tools=tools, max_tokens=max_tokens):
                yield t
            return
        got = False
        try:
            async for t in self.helper.stream(messages, images=images, tools=tools, max_tokens=max_tokens):
                got = got or bool(t.strip())
                yield t
        except Exception:
            self.escalated = True
            if got:
                raise  # part of a reply ran already: the loop retries the turn on the main model
            self.active = self.main
            async for t in self.main.stream(messages, images=images, tools=tools, max_tokens=max_tokens):
                yield t
            return
        if not got:
            self.escalated = True  # an empty reply: the next try uses the main model


def tiered(main, spec: str, cfg, build):
    """`main` wrapped with its cheaper helper when there is one; `build(spec, cfg)` makes a provider."""
    h = helper_spec(spec)
    if h is None or h == spec:
        return main
    try:
        helper = build(h, cfg)
    except Exception:
        return main  # no key for the helper's vendor, or another setup problem: as before
    return TieredProvider(main, helper)
