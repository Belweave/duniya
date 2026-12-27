#!/bin/sh
# A loop that passes a function value to a call with `mut`, then declares a local, then hands a
# closure that takes that local to another call, is refused: "BIR ownership rule UseUninit:
# reading from an uninitialized or already-moved slot", at the first of the three lines. Nothing
# in the loop is moved, and nothing is read before it is set.
#
# Two forms are built, each in a new folder. `works` has the local declared one line earlier,
# before the call that takes the function value, and must pass: it shows that the toolchain builds
# and runs such a loop here. `refused` has the two lines the other way round. Ends in REPRODUCED
# (that second form is refused with UseUninit) or NOT REPRODUCED: ... (it ran and passed); exit 0
# for both. Anything else is COULD NOT RUN, exit 1.
#
#   run.sh            the two forms as above
#   run.sh --works    `works` is put where `refused` belongs, so the run must end in
#                     NOT REPRODUCED: this is how the check is shown to go both ways
here=$(cd "$(dirname "$0")" && pwd -P)
case "${1:-}" in
    "") second=refused ;;
    --works) second=works ;;
    *) echo "usage: run.sh [--works]"; exit 1 ;;
esac
command -v blood >/dev/null 2>&1 || PATH="$HOME/.blood/bin:$PATH"
tmp=$(mktemp -d "${TMPDIR:-/tmp}/repro.XXXXXX") || { echo "COULD NOT RUN: no temporary folder"; exit 1; }
trap 'rm -rf "$tmp"' EXIT
try() {   # try FOLDER FORM: the output of `blood test` on that form, in a folder of its own
    mkdir -p "$tmp/$1/probe/src"
    cp "$here/workspace.blood" "$tmp/$1/" && cp "$here/probe/package.blood" "$tmp/$1/probe/" &&
        cp "$here/forms/$2.blood" "$tmp/$1/probe/src/probe.blood" || return 1
    (cd "$tmp/$1" && BLOOD_NO_VERDICT_CACHE=1 blood test probe </dev/null 2>&1)
}
mkdir -p "$tmp/v" && cp "$here/workspace.blood" "$tmp/v/"
echo "$(cd "$tmp/v" && blood --version), $(uname -sm)"
control=$(try first works)
echo "works:   $(echo "$control" | tail -1)"
case "$control" in
    *"executed=1 passed=1 failed=0 skipped=0 refused=0"*) ;;
    *) echo "$control"; echo "COULD NOT RUN: the form that should pass did not"; exit 1 ;;
esac
fault=$(try second "$second")
echo "$second: $(echo "$fault" | tail -1)"
echo "$fault" | grep -F -A 4 'UseUninit'
case "$fault" in
    *"BIR ownership rule UseUninit"*"executed=0"*"refused=1"*) echo "REPRODUCED"; exit 0 ;;
    *"executed=1 passed=1 failed=0 skipped=0 refused=0"*)
        if [ "$second" = works ]; then echo "NOT REPRODUCED: the form with the local declared before the call was built, ran and passed"
        else echo "NOT REPRODUCED: the form with the local declared after the call was built, ran and passed"; fi
        exit 0 ;;
esac
echo "$fault"
echo "COULD NOT RUN: the test was neither refused in this way nor passed"
exit 1
