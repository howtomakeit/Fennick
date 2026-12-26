"""Fennick 360: the built-in Insta360 Studio playbook reaches the model only
while Studio is the app Fennick works in, and the stay-in-Studio rule only in
Private mode with Studio as the target. Neither reaches any other app."""

import asyncio

import pytest

from freefall.brain.playbooks import playbook_for
from freefall.brain.prompt import build_context
from freefall.config import Config
from freefall.server.session import Session
from freefall.types import Frame

from test_brain import make

MARK = "Fennick's playbook for Insta360 Studio"
STAY = "You work only in Insta360 Studio"


def context_with(**kw):
    frame = Frame(b"\xff\xd8jpeg", 1280, 800, 0.0)
    return build_context(task="export", frame=frame, turn=1, max_turns=3, held="none", confirmed=[], feedback=[], **kw)


@pytest.mark.parametrize("name", ["Insta360 Studio", "insta360 studio.app", " Insta360 Studio 2025 "])
def test_studio_names_find_the_playbook(name):
    found = playbook_for(name)
    assert found and found[0] == "Insta360 Studio"
    assert any("Auto Frame" in line for line in found[1])


@pytest.mark.parametrize("name", [None, "", "Mail", "Insta360 Studio Helper", "Insta360", "Photoshop"])
def test_other_apps_get_no_playbook(name):
    assert playbook_for(name) is None


def test_context_shows_the_playbook_and_the_rule_only_when_given():
    assert MARK not in context_with() and STAY not in context_with()
    ctx = context_with(playbook=playbook_for("Insta360 Studio"), stay_in="Insta360 Studio")
    assert MARK in ctx and STAY in ctx
    assert "safety rules" in ctx  # the playbook never outranks safety


def test_the_model_sees_the_playbook_only_while_studio_is_in_front():
    fronts = ["Insta360 Studio", "Finder"]
    brain, provider, _, _ = make(["click 5 5\n", 'done "ok"\n'])
    brain.frontmost_app = lambda: fronts.pop(0) if len(fronts) > 1 else fronts[0]
    assert asyncio.run(brain.run("export my clips")).status == "done"
    first, second = (c["messages"][1].content for c in provider.calls)
    assert MARK in first and MARK not in second
    assert STAY not in first  # not Private mode: no stay-in rule


def session(tmp_path):
    return Session(Config(provider="fake:demo", decider="fake", data_dir=str(tmp_path / "data")))


def test_private_mode_on_studio_adds_the_stay_in_rule(tmp_path):
    s = session(tmp_path)
    try:
        b = s.brain()
        assert b.target_app() is None
        s.target_app = "Insta360 Studio"
        assert b.target_app() == "Insta360 Studio" and playbook_for(b.notes_app())
        s.target_app = "Mail"
        assert playbook_for(b.notes_app()) is None
    finally:
        s.tasks.close()


def test_a_run_in_private_mode_on_studio_tells_the_model_to_stay_there():
    brain, provider, _, _ = make(['done "ok"\n'])
    brain.target_app = lambda: "Insta360 Studio"
    brain.notes_app = lambda: "Insta360 Studio"
    assert asyncio.run(brain.run("auto frame the long clip")).status == "done"
    ctx = provider.calls[0]["messages"][1].content
    assert MARK in ctx and STAY in ctx
