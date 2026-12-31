#!/bin/sh
# Make a local kit from a checkout with its libraries and pinned compiler already installed.
set -eu
cd "$(dirname "$0")/../.."
dest=${1:-out/ready}
mkdir -p "$dest" bin
export COPYFILE_DISABLE=1
dest=$(cd "$dest" && pwd)
name=duniya-$(uname -s)-$(uname -m).tar.gz
want=$(sed -n 's/^ *toolchain: *"\([0-9.]*\)".*/\1/p' workspace.blood)
compiler=${DUNIYA_COMPILER:-$HOME/.blood/toolchains/v$want}
export BLOOD_TOOLCHAIN=$want
"$compiler/blood" --version | grep "^blood $want " || { echo "Need Blood $want in $compiler" >&2; exit 1; }
tools/vendor.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
kit=$tmp/kit
mkdir -p "$kit/bin" "$kit/compiler"
"$compiler/blood" build --release --export-rt duniya.main -o "$kit/bin/duniya"
# Take only named, tracked files, including the working copies of the two patched libraries.
git ls-files -z -- LICENSE README.md CONTRIBUTING.md workspace.blood package.lock pkg docs skills starters game examples tools/motion > "$tmp/list"
tar -cf "$tmp/engine" --null -T "$tmp/list"
tar -xf "$tmp/engine" -C "$kit"
for lib in bgpu bbox3d; do
    mkdir -p "$kit/vendor/$lib"
    git -C "vendor/$lib" ls-files -z -- pkg LICENSE README.md THIRD-PARTY-NOTICES.md > "$tmp/list"
    tar -C "vendor/$lib" -cf "$tmp/lib" --null -T "$tmp/list"
    tar -xf "$tmp/lib" -C "$kit/vendor/$lib"
done
for part in blood share std-store LICENSE THIRD-PARTY-NOTICES.md UNICODE-LICENSE.txt; do cp -R "$compiler/$part" "$kit/compiler/"; done
ln -s ../compiler/blood "$kit/bin/blood"
COPYFILE_DISABLE=1 tar -C "$kit" -czf "$tmp/$name" .
mv "$tmp/$name" "$dest/$name"
cp tools/install/ready.sh "$dest/install.sh"
cd "$dest"
if command -v sha256sum >/dev/null; then sha256sum "$name"; else shasum -a 256 "$name"; fi > "$name.sha256"
echo "sh '$dest/install.sh'"
