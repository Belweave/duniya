#!/bin/sh
# Local install. Keep this script, the kit and its checksum together.
set -eu
from=$(cd "${1:-$(dirname "$0")}" && pwd)
name=duniya-$(uname -s)-$(uname -m).tar.gz
cd "$from"
test -f "$name" && test -f "$name.sha256" || { echo "No $name and checksum in $from" >&2; exit 1; }
if command -v sha256sum >/dev/null; then got=$(sha256sum "$name"); else got=$(shasum -a 256 "$name"); fi
test "$got" = "$(cat "$name.sha256")" || { echo "Wrong checksum for $name. Get a fresh copy." >&2; exit 1; }
root=$HOME/.duniya
test ! -e "$root" && test ! -L "$root" || { echo "$root already exists. Move it aside before installing." >&2; exit 1; }
tmp=$(mktemp -d "$HOME/.duniya.XXXXXXXX")
trap 'rm -rf "$tmp"' EXIT
tar -xzf "$name" -C "$tmp"
"$tmp/bin/blood" --version
"$tmp/bin/duniya" new --list >/dev/null
mv "$tmp" "$root"
echo 'Installed. To remove it, move ~/.duniya to the trash.'
echo 'export PATH="$HOME/.duniya/bin:$PATH"'
echo 'duniya doctor && duniya new my-game --bare && cd my-game && ./duniya load && ./duniya look'
