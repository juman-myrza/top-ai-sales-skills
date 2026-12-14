#!/usr/bin/env sh
# Dry run by default. Install from checkout or bootstrap a selected branch.
set -eu
REPO_URL="${SALES_SKILLS_REPO:-https://github.com/juman-myrza/top-ai-sales-skills.git}"
REF="${SALES_SKILLS_REF:-main}"
if [ "${1:-}" = "--help" ] || [ "${1:-}" = "-h" ]; then
    echo "install.sh [--target DIR] [--apply] [--force] [--skill NAME ...] [--no-backup]"
    echo "For remote bootstrap, set SALES_SKILLS_REF or put --ref=BRANCH first."
    exit 0
fi
case "${1:-}" in
    --ref=*) REF="${1#--ref=}"; shift ;;
esac
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" 2>/dev/null && pwd || true)
if [ -n "$script_dir" ] && [ -f "$script_dir/scripts/install_skills.py" ]; then
    exec python3 "$script_dir/scripts/install_skills.py" "$@"
fi
tmp=$(mktemp -d "${TMPDIR:-/tmp}/sales-skills-install.XXXXXX")
trap 'rm -rf "$tmp"' EXIT
trap 'exit 1' INT TERM
git clone --depth 1 --branch "$REF" "$REPO_URL" "$tmp/repo"
python3 "$tmp/repo/scripts/install_skills.py" "$@"
