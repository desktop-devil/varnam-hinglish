#!/usr/bin/env bash
#
# Remove varnam-hinglish and restore the original varnam scheme/learnings.
#
set -euo pipefail

LANG_ID="${VARNAM_LANG:-hi}"
SCHEME="${VARNAM_SCHEME:-/usr/local/share/varnam/schemes/$LANG_ID.vst}"

if [ "$(id -u)" -eq 0 ]; then
  TARGET_USER="${SUDO_USER:-root}"
else
  TARGET_USER="$(id -un)"
fi
TARGET_HOME="$(getent passwd "$TARGET_USER" | cut -d: -f6)"
LEARNINGS="$TARGET_HOME/.local/share/varnam/learnings/$LANG_ID.vst.learnings"
BACKUP="$TARGET_HOME/.varnam-hinglish-backup"

echo "== varnam-hinglish uninstaller =="
if [ -f "$BACKUP/$LANG_ID.vst.orig" ]; then
  sudo cp "$BACKUP/$LANG_ID.vst.orig" "$SCHEME"
  echo "restored scheme from backup"
else
  echo "no scheme backup found - leaving $SCHEME untouched"
fi
if [ -f "$BACKUP/$LANG_ID.vst.learnings.orig" ]; then
  cp "$BACKUP/$LANG_ID.vst.learnings.orig" "$LEARNINGS"
  echo "restored learnings from backup"
else
  echo "no learnings backup found - leaving learnings untouched"
fi
if command -v ibus >/dev/null 2>&1; then ibus restart >/dev/null 2>&1 || true; fi
echo "Done."
