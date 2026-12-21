#!/usr/bin/env bash
# Reset ./observe-work from ~/observe-work. Leaves the rest of this repo alone.
# Keeps observe-work/data and observe-work/calibration_bundle/synthetic*.
# Dry run by default; pass --yes to apply.
set -euo pipefail

src="${HOME}/observe-work"
repo="$(cd "$(dirname "$0")" && pwd)"
dst="${repo}/observe-work"

[[ "$(basename "$repo")" == "customer-cqt-wilkowski" ]] || { echo "refusing to sync into ${dst}" >&2; exit 1; }
[[ -d "$src" ]] || { echo "source missing: ${src}" >&2; exit 1; }
mkdir -p "$dst"

flags=(-a --delete -i
  --exclude '/data'
  --exclude '/calibration_bundle/synthetic*')

if [[ "${1:-}" != "--yes" ]]; then
  flags+=(-n)
  echo "dry run (re-run with --yes to apply):"
fi

rsync "${flags[@]}" "${src}/" "${dst}/"
