#!/bin/sh
# Sets up Duniya: gets the source, makes sure of the one Blood version it is pinned to, builds the
# `duniya` program, and checks that it answers. Safe to run twice.
#
#     sh install.sh [--dir DIR] [--repo URL]
#
# What it touches:
#   DIR             the source and the program, DIR/bin/duniya (default: ./duniya)
#   ~/.blood        Blood's toolchain, only if the pinned version is missing. Blood's own installer puts
#                   it there and checks its sums. A Blood you already use stays your default.
#   ~/.cache/blood  Blood's build cache
# It asks for no password, edits no shell file, and sends nothing anywhere.
set -eu

repo=${DUNIYA_REPO:-https://github.com/Belweave/duniya}
dir=${DUNIYA_DIR:-duniya}

say() { printf '%s\n' "duniya: $*"; }
die() { printf '%s\n' "duniya: $*" >&2; exit 1; }

while [ $# -gt 0 ]; do
  case $1 in
    --dir) [ $# -ge 2 ] || die "--dir needs a folder"; dir=$2; shift 2 ;;
    --repo) [ $# -ge 2 ] || die "--repo needs an address"; repo=$2; shift 2 ;;
    -h|--help) sed -n '2,13s/^# \{0,1\}//p' "$0"; exit 0 ;;
    *) die "unknown option $1; there are --dir, --repo and --help" ;;
  esac
done

main() {
  case "$(uname -s) $(uname -m)" in
    "Darwin arm64") ;;
    "Linux x86_64") say "On Linux the world, the daemon and the MCP server work. There is no window there." ;;
    *) die "this is $(uname -s) on $(uname -m). Duniya runs on macOS with Apple silicon, and in part on x86-64 Linux." ;;
  esac
  for tool in git curl; do command -v "$tool" >/dev/null 2>&1 || die "\`$tool\` is missing; install it and run this again"; done
  if [ "$(uname -s)" = Darwin ]; then
    xcode-select -p >/dev/null 2>&1 || die "Apple's command line tools are missing: run \`xcode-select --install\`, then this again"
  fi

  # 1. the source
  if [ -f "$dir/duniya.project" ] && git -C "$dir" rev-parse --git-dir >/dev/null 2>&1; then
    if [ -n "$(git -C "$dir" status --porcelain --untracked-files=no)" ]; then
      say "$dir has changes of yours, so it is built as it stands, not updated"
    else
      say "updating $dir"
      git -C "$dir" pull --quiet --ff-only || say "could not update; going on with what is there"
    fi
  elif [ -e "$dir" ] && [ -n "$(ls -A "$dir" 2>/dev/null)" ]; then
    die "$dir is there and is not Duniya. Nothing was changed. Pass --dir with another folder."
  else
    say "getting the source into $dir"
    git clone --quiet "$repo" "$dir" || die "could not clone $repo"
  fi
  "$dir/tools/vendor.sh" --get || die "could not get the two libraries under vendor/"
  dir=$(cd "$dir" && pwd)

  # 2. Blood, at the version the project itself names
  want=$(sed -n 's/^ *toolchain: *"\([0-9.]*\)".*/\1/p' "$dir/workspace.blood")
  [ -n "$want" ] || die "$dir/workspace.blood names no Blood version"
  PATH="$HOME/.blood/bin:$PATH"; export PATH
  # named, so that a newer Blood that is the machine's default does not refuse this one
  BLOOD_TOOLCHAIN=${BLOOD_TOOLCHAIN:-$want}; export BLOOD_TOOLCHAIN
  if ! (cd "$dir" && blood --version 2>/dev/null) | grep -q "^blood $want "; then
    say "installing Blood $want into ~/.blood"
    tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
    curl -fsSL --proto '=https' -o "$tmp/blood.sh" https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh || die "could not get Blood's installer"
    if [ -x "$HOME/.blood/bin/blood" ]; then sh "$tmp/blood.sh" --version "$want" --no-default; else sh "$tmp/blood.sh" --version "$want"; fi
    (cd "$dir" && blood --version) | grep -q "^blood $want " || die "Blood $want is installed, but \`blood --version\` in $dir does not say so"
  fi

  # 3. the program
  say "building the program with Blood $want. The first time takes some minutes."
  (cd "$dir" && blood pkg fetch) || die "could not get the packages named in package.lock"
  mkdir -p "$dir/bin"
  (cd "$dir" && blood build --release --export-rt duniya.main -o bin/duniya) || die "the build failed; what Blood said is above"
  (cd "$dir" && ./bin/duniya status >/dev/null) || die "the program was built but does not answer \`duniya status\`"

  say "ready."
  cat <<END

  cd $dir
  export PATH="$dir/bin:\$HOME/.blood/bin:\$PATH"
  duniya load gym && duniya step 600 && duniya look

For your agent:  claude mcp add duniya -- "$dir/bin/duniya" mcp
Its skill:       $dir/skills/duniya/SKILL.md
END
}

# All of it is read before any of it runs, so a download cut short does nothing.
main
