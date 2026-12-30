#!/usr/bin/env bash
set -euo pipefail

# Local Linux script to refresh Cabinet docs & approved screenshots from ../cabinet
# (or ../cabinet-poc-rust-slint) and rebuild + verify docs.cabinet.directory.
#
# Usage:
#   ./scripts/sync-from-cabinet.sh
#   ./scripts/sync-from-cabinet.sh --captures ../cabinet/visual-review-rounds/<round>/bundle --reviewed-manifest-sha256 <sha256>

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
CAPTURES_DIR=""
REVIEWED_SHA=""
ROUND_NAME=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --captures) CAPTURES_DIR="$2"; shift 2 ;;
    --reviewed-manifest-sha256) REVIEWED_SHA="$2"; shift 2 ;;
    --round) ROUND_NAME="$2"; shift 2 ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
done

if [[ -n "$CAPTURES_DIR" ]]; then
  MANIFEST="$CAPTURES_DIR/manifest.json"
  if [[ ! -f "$MANIFEST" ]]; then
    echo "ERROR: manifest.json not found at $MANIFEST" >&2
    exit 1
  fi
  ACTUAL_SHA="$(sha256sum "$MANIFEST" | awk '{print $1}')"
  if [[ -z "$REVIEWED_SHA" ]]; then
    echo "Manifest validated: $MANIFEST"
    echo "Manifest SHA-256:   $ACTUAL_SHA"
    echo "Review the captures for public suitability, then re-run with:"
    echo "  $0 --captures \"$CAPTURES_DIR\" --reviewed-manifest-sha256 $ACTUAL_SHA"
    exit 0
  fi
  if [[ "$ACTUAL_SHA" != "$REVIEWED_SHA" ]]; then
    echo "ERROR: manifest SHA-256 mismatch: expected $REVIEWED_SHA, got $ACTUAL_SHA" >&2
    exit 1
  fi
  python3 - "$REPO_ROOT" "$CAPTURES_DIR" "$ROUND_NAME" <<'PY'
import json, pathlib, shutil, sys
from urllib.parse import quote
repo = pathlib.Path(sys.argv[1])
cap_dir = pathlib.Path(sys.argv[2])
round_override = sys.argv[3]
manifest = json.loads((cap_dir / "manifest.json").read_text(encoding="utf-8"))
by_id = {c["id"]: c for c in manifest["captures"]}
ill_path = repo / "content" / "illustrations.json"
ill = json.loads(ill_path.read_text(encoding="utf-8"))
round_name = round_override or cap_dir.parent.name
ill["review_round"] = round_name
ill["source_revision"] = manifest.get("source_revision", ill["source_revision"])
for slot in ill["slots"]:
    cid = slot["capture_id"]
    if cid not in by_id:
        raise SystemExit(f"Capture {cid} not found in {cap_dir}/manifest.json")
    cap = by_id[cid]
    shutil.copy2(cap_dir / "images" / cap["image"], repo / slot["image"])
    slot["sha256"] = cap["sha256"]
    slot["width"] = cap["width"]
    slot["height"] = cap["height"]
    slot["feedback_url"] = (
        f"{ill['feedback_base_url']}?round={quote(round_name)}"
        f"&capture={quote(cid)}&sha256={cap['sha256']}"
        f"&source={quote(ill['source_revision'])}"
    )
ill_path.write_text(json.dumps(ill, indent=2) + "\n", encoding="utf-8", newline="\n")
print(f"Updated {len(ill['slots'])} approved screenshots from round {round_name}")
PY
fi

python3 "$REPO_ROOT/scripts/build-site.py"
python3 "$REPO_ROOT/scripts/verify-docs.py"
