#!/usr/bin/env bash
# Reset ./observe-work from ~/observe-work. Leaves the rest of this repo alone.
# Keeps observe-work/data, observe-work/calibration_bundle/synthetic* and everything this direction must not write:
# CQT's code and config (cqt/, configuration/*_CQT*, configuration_artiq.py, classical, tools) and
# quarc.toml, which lists the cqt package.
#
# --reverse copies the other way, ./observe-work -> ~/observe-work, including CQT's config files.
# It never deletes, skips files that are newer in ~/observe-work, and backs up what it overwrites.
#
# Dry run by default; pass --yes to apply.
set -euo pipefail

src="${HOME}/observe-work"
repo="$(cd "$(dirname "$0")" && pwd)"
dst="${repo}/observe-work"

reverse= apply=
for arg in "$@"; do
  case "$arg" in
    --reverse) reverse=1 ;;
    --yes) apply=1 ;;
    *) echo "usage: $0 [--reverse] [--yes]" >&2; exit 2 ;;
  esac
done

[[ "$(basename "$repo")" == "customer-cqt-wilkowski" ]] || { echo "refusing to sync into ${dst}" >&2; exit 1; }
[[ -d "$src" ]] || { echo "source missing: ${src}" >&2; exit 1; }
mkdir -p "$dst"

flags=(-a -i
  --exclude '/data'
  --exclude '/cqt' --exclude '/classical' --exclude '/tools' --exclude '/quarc.toml'
  --exclude '.env' --exclude '.venv' --exclude '.quarc' --exclude '__pycache__' --exclude '.ruff_cache'
  --exclude '/.claude' --exclude '/.cursor')

if [[ -n "$reverse" ]]; then
  from="$dst" to="$src"
  # shortcut: files deleted or renamed in the repo stay in ~/observe-work; remove those by hand.
  flags+=(-c -u --backup --backup-dir="${HOME}/observe-work-backups/$(date +%Y%m%d_%H%M%S)"
    --exclude '/calibration_bundle')   # local calibration results stay local
else
  from="$src" to="$dst"
  flags+=(--delete
    --exclude '/calibration_bundle/synthetic*'
    --exclude '/configuration/*_CQT*' --exclude '/configuration/configuration_artiq.py')
fi

if [[ -z "$apply" ]]; then
  flags+=(-n)
  echo "dry run (re-run with --yes to apply):"
fi

rsync "${flags[@]}" "${from}/" "${to}/"
