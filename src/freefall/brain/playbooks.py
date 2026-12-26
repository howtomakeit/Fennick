"""Fennick's built-in playbooks: how one app works, written by Fennick (not
the user, not the app), so the model knows where things are and which steps
a job takes. A playbook reaches the model only while its app is the one
Fennick works in (the Private mode target, else the app in front), next to
the user's own notes for that app. It never weakens the safety rules.

Fennick 360 is the first: Insta360 Studio on the Mac."""

from __future__ import annotations

from ..app_notes import app_key

INSTA360_STUDIO = [
    "Layout: the Media page lists imported clips and photos; the Project Management sidebar groups them. "
    "The Export icon is at the top right. Video Export Settings opens from it. Task Center shows exports "
    "running now; Export Records lists finished and failed exports. Settings is in the Insta360 Studio menu.",
    "Import: connect the camera or SD card; Studio recognizes it and offers to import all files or the ones "
    "picked. Wait until the import finishes before editing.",
    "Auto Frame: right-click a clip on the Media page, choose Start Auto Frame, wait for it to finish, then "
    "pick from the highlight clips and export them. It works on 360 videos longer than 10 seconds, not on "
    "Timelapse, Bullet Time or Slow Motion footage. If the menu item is missing, say why and stop.",
    "Preset export: select the clips, open the Export icon, choose the saved export preset the user names "
    "(resolution, bitrate, codec), add the clips to the export queue and start it. The queue runs one file "
    "at a time; do not start a second export while one runs.",
    "Check exports: open Task Center and Export Records and report which files finished and which failed, "
    "by name.",
    "Timelapse: select more than 24 interval photos, click Export and pick the video settings.",
    "Archive originals: export trimmed or stabilized clips as the original file with Media Type: "
    "Video (Original).",
    "Hardware acceleration (one-time setup, only when the user asks): Settings > User Preference > Codecs > "
    "Exporter Codec.",
    "Exports and imports can take minutes: wait and look again rather than clicking more. Never delete clips, "
    "projects or files on the camera or card unless the user asks, and confirm first.",
]

# app_key(name) -> (shown name, lines). Keys are matched exactly, plus the
# version suffixes Insta360 has shipped ("Insta360 Studio 2025").
PLAYBOOKS: dict[str, tuple[str, list[str]]] = {
    "insta360 studio": ("Insta360 Studio", INSTA360_STUDIO),
}


def _key(app: str) -> str | None:
    key = app_key(app)
    if key in PLAYBOOKS:
        return key
    for known in PLAYBOOKS:
        rest = key.removeprefix(known)
        if rest != key and rest.strip().isdigit():
            return known
    return None


def playbook_for(app: str | None) -> tuple[str, list[str]] | None:
    """The built-in playbook for this app (shown name, lines), or None."""
    if not isinstance(app, str) or not app.strip():
        return None
    key = _key(app)
    return PLAYBOOKS[key] if key else None
