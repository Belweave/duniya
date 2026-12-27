#!/bin/sh
# A `Dep` that lacks `allow_ffi: true` is reported in the package it points at, not in the
# package that wrote it.
#
# Two packages in one workspace: `low` declares `ffi` and has one test; `high` depends on it
# with `Dep { name: "low" }`. The workspace is checked twice, each time in a new folder: first
# with `allow_ffi: true` added to that `Dep`, which must be clean (it shows the toolchain works
# here), then as written. Ends in REPRODUCED (`blood check high` is clean while `blood check low`
# refuses `low`'s own test) or NOT REPRODUCED (`high` is refused, or `low` is not); exit 0 for
# both. Anything else is COULD NOT RUN, exit 1.
#
# Already reported upstream as anomalyco/blood#2623; ISSUE.md is a comment for that issue.
here=$(cd "$(dirname "$0")" && pwd -P)
command -v blood >/dev/null 2>&1 || PATH="$HOME/.blood/bin:$PATH"
tmp=$(mktemp -d "${TMPDIR:-/tmp}/repro.XXXXXX") || { echo "COULD NOT RUN: no temporary folder"; exit 1; }
trap 'rm -rf "$tmp"' EXIT
for kind in granted as-written; do
    mkdir -p "$tmp/$kind" && cp -R "$here/workspace.blood" "$here/low" "$here/high" "$tmp/$kind/" || { echo "COULD NOT RUN: no copy"; exit 1; }
done
sed 's/Dep { name: "low" }/Dep { name: "low", allow_ffi: true }/' "$here/high/package.blood" > "$tmp/granted/high/package.blood"
grep -q 'allow_ffi: true' "$tmp/granted/high/package.blood" || { echo "COULD NOT RUN: the Dep line was not found"; exit 1; }
echo "$(cd "$tmp/granted" && blood --version), $(uname -sm)"
say() {   # say FOLDER COMMAND..: run it there and print its last line beside the command
    out=$(cd "$tmp/$1" && shift && BLOOD_NO_VERDICT_CACHE=1 blood "$@" </dev/null 2>&1)
    last=$(echo "$out" | tail -1)
    shift; printf '  blood %-11s %s\n' "$*" "$last"
}
echo 'with Dep { name: "low", allow_ffi: true }:'
say granted check low;  g_low=$last
say granted check high; g_high=$last
say granted test low;   g_test=$last
case "$g_low|$g_high|$g_test" in
    "ok: check|ok: check|"*"executed=1 passed=1 failed=0 skipped=0 refused=0") ;;
    *) echo "COULD NOT RUN: the workspace is not clean with allow_ffi: true"; exit 1 ;;
esac
echo 'with Dep { name: "low" }:'
say as-written check high; high=$last
say as-written check low;  low=$last; low_out=$out
say as-written test low
echo "$low_out" | grep -F "rejected"
case "$high" in
    "ok: check") ;;
    *refused*) echo "NOT REPRODUCED"; exit 0 ;;
    *) echo "COULD NOT RUN: blood check high said neither"; exit 1 ;;
esac
case "$low" in
    "ok: check") echo "NOT REPRODUCED"; exit 0 ;;
    *refused*) case "$low_out" in *'cannot provide `low.C`'*'low/src/low.blood'*) echo "REPRODUCED"; exit 0 ;; esac ;;
esac
echo "$low_out"
echo "COULD NOT RUN: blood check low said neither"
exit 1
