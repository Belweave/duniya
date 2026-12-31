#!/bin/sh
# Make a local kit from a checkout with its libraries and pinned compiler already installed.
# On a Mac, DUNIYA_SIGN_AS=HASH signs its programs with that identity (`security find-identity -v -p codesigning`), as Apple's notary wants them. DUNIYA_BLOOD_SOURCE=DIR is Blood's source at the pinned version, if it is here already.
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
git ls-files -z -- LICENSE README.md CONTRIBUTING.md workspace.blood package.lock pkg docs skills starters game tools/gate vendor/dhak > "$tmp/list"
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
if [ -n "${DUNIYA_SIGN_AS:-}" ]; then
    # Both load what no team of theirs has signed: `duniya` the game it has just built, `blood` an LLVM of the machine's own. Nothing else is allowed them.
    cat > "$tmp/loads" <<'END'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict><key>com.apple.security.cs.disable-library-validation</key><true/></dict></plist>
END
    find "$kit" -type f -exec file {} + | sed -n 's/: *Mach-O .*//p' > "$tmp/programs"
    while IFS= read -r at; do
        codesign --force --sign "$DUNIYA_SIGN_AS" --timestamp --options runtime --entitlements "$tmp/loads" "$at"
        codesign --verify --strict "$at"
        echo "signed ${at#"$kit/"}"
    done < "$tmp/programs"
    grep -q '/bin/duniya$' "$tmp/programs" && grep -q '/compiler/blood$' "$tmp/programs" || { echo "A program of the kit was not signed" >&2; exit 1; }
    # A compiler takes only the library store that was sealed by its very bytes, and the signature changed them. This wants Blood's source, and its LLVM on this machine.
    source=${DUNIYA_BLOOD_SOURCE:-$tmp/blood-source}
    [ -d "$source" ] || git -c advice.detachedHead=false clone -q --depth 1 --branch "v$want" https://github.com/anomalyco/blood "$source"
    rm -rf "$kit/compiler/std-store"; mkdir "$kit/compiler/std-store"
    (cd "$source" && env -u BLOOD_TOOLCHAIN "$kit/compiler/blood" build --std-store "$kit/compiler/std-store")
fi
COPYFILE_DISABLE=1 tar -C "$kit" -czf "$tmp/$name" .
mv "$tmp/$name" "$dest/$name"
cp tools/install/ready.sh "$dest/install.sh"
cd "$dest"
if command -v sha256sum >/dev/null; then sha256sum "$name"; else shasum -a 256 "$name"; fi > "$name.sha256"
echo "sh '$dest/install.sh'"
