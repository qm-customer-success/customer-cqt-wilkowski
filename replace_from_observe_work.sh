#!/usr/bin/env bash
# Reset ./observe-work from ~/observe-work. Leaves the rest of this repo alone.
# Keeps observe-work/data, observe-work/calibration_bundle/synthetic* and everything that exists only here:
# CQT's code and config (cqt/, configuration/*_CQT*, configuration_artiq.py, classical, tools) and
# quarc.toml, which lists the cqt package.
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
  --exclude '/calibration_bundle/synthetic*'
  --exclude '/configuration/*_CQT*' --exclude '/configuration/configuration_artiq.py'
  --exclude '/cqt' --exclude '/classical' --exclude '/tools' --exclude '/quarc.toml'
  --exclude '.env' --exclude '.venv' --exclude '.quarc' --exclude '__pycache__' --exclude '.ruff_cache'
  --exclude '/.claude' --exclude '/.cursor')

if [[ "${1:-}" != "--yes" ]]; then
  flags+=(-n)
  echo "dry run (re-run with --yes to apply):"
fi

rsync "${flags[@]}" "${src}/" "${dst}/"
