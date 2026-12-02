#!/usr/bin/env bash
#
# varnam-hinglish installer
#
# Adds MS-Indic-style Hindi phonetic typing on top of a varnam (IBus) install,
# plus an English-loanword layer (e.g. "can" -> केन, "of" -> ऑफ़, "cola" -> कोला).
#
# Usage:
#   ./install.sh              # full install (bulk training + dictionaries + ibus)
#   ./install.sh --no-bulk    # skip bulk training from hi_IN.dic
#
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
SCHEME="${VARNAM_SCHEME:-/usr/local/share/varnam/schemes/hi.vst}"
LANG_ID="${VARNAM_LANG:-hi}"

# Resolve the real desktop user even when run through sudo.
if [ "$(id -u)" -eq 0 ]; then
  TARGET_USER="${SUDO_USER:-root}"
else
  TARGET_USER="$(id -un)"
fi
TARGET_HOME="$(getent passwd "$TARGET_USER" | cut -d: -f6)"
LEARNINGS="${VARNAM_LEARNINGS:-$TARGET_HOME/.local/share/varnam/learnings/$LANG_ID.vst.learnings}"
BACKUP="$TARGET_HOME/.varnam-hinglish-backup"

run_as_target() {
  if [ "$(id -u)" -eq 0 ] && [ "$TARGET_USER" != "root" ]; then
    sudo -u "$TARGET_USER" HOME="$TARGET_HOME" "$@"
  else
    "$@"
  fi
}

echo "== varnam-hinglish installer =="

# --- 1. dependency check -----------------------------------------------------
if ! command -v varnamcli >/dev/null 2>&1; then
  cat <<'EOF'
varnam is not installed. Install the base pieces first:

  1. GoVarnam (library + CLI):
     bash <(curl -s https://raw.githubusercontent.com/varnamproject/govarnam/master/quick-installer.sh)
  2. Hindi language support (scheme):  https://github.com/varnamproject/schemes/releases
  3. IBus engine:                     https://github.com/varnamproject/govarnam-ibus

Then re-run this installer.
EOF
  exit 1
fi
if [ ! -f "$SCHEME" ]; then
  echo "Hindi scheme not found at: $SCHEME"
  echo "Install Hindi support from https://github.com/varnamproject/schemes/releases"
  exit 1
fi

# --- 2. backups --------------------------------------------------------------
mkdir -p "$BACKUP"
if [ ! -f "$BACKUP/$LANG_ID.vst.orig" ]; then
  sudo cp "$SCHEME" "$BACKUP/$LANG_ID.vst.orig"
  echo "backed up scheme -> $BACKUP/$LANG_ID.vst.orig"
fi
if [ -f "$LEARNINGS" ] && [ ! -f "$BACKUP/$LANG_ID.vst.learnings.orig" ]; then
  cp "$LEARNINGS" "$BACKUP/$LANG_ID.vst.learnings.orig"
  echo "backed up learnings -> $BACKUP/$LANG_ID.vst.learnings.orig"
fi

# --- 3. bulk vocabulary (optional) ------------------------------------------
if [ "${1:-}" != "--no-bulk" ]; then
  if [ -f /usr/share/hunspell/hi_IN.dic ]; then
    run_as_target python3 "$HERE/scripts/train_bulk.py" || echo "bulk training skipped"
  else
    echo "note: install 'hunspell-hi' for the full curated vocabulary (skipping bulk)."
  fi
fi

# --- 4. dictionaries ---------------------------------------------------------
sudo python3 "$HERE/scripts/apply.py" scheme --scheme "$SCHEME"
run_as_target python3 "$HERE/scripts/apply.py" learnings --learnings "$LEARNINGS"

# --- 5. IBus configuration ---------------------------------------------------
if command -v gsettings >/dev/null 2>&1; then
  run_as_target gsettings set org.freedesktop.ibus.general preload-engines \
    "['xkb:us::eng', 'varnam-${LANG_ID}']" || true
  run_as_target gsettings set org.cinnamon.desktop.input-sources sources \
    "[('xkb', 'us'), ('ibus', 'varnam-${LANG_ID}')]" || true
fi
run_as_target ibus restart >/dev/null 2>&1 || true

cat <<EOF

Installed. Switch input source with Super+Space (or Alt+Shift).
Try:  varnamcli -s $LANG_ID bharat    # -> भारत
      varnamcli -s $LANG_ID can       # -> केन

Customise words in data/*.tsv, then run:  ./install.sh --no-bulk
EOF
