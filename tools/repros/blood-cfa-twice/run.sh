#!/bin/sh
# A test that reads the address of a C symbol and asserts on a float is refused: the compiler
# writes two LLVM values named `%cfa_N` into one function and the C compiler step rejects it.
#
# Two forms are built, each in a new folder. `in-a-function` reads the address in a function of
# its own and must pass: it shows that the toolchain can build and run such a test here.
# `in-the-test` reads it in the test's own body. Ends in REPRODUCED (that second form is refused
# with "multiple definition of local value named 'cfa_N'") or NOT REPRODUCED (it ran and passed);
# exit 0 for both. Anything else is COULD NOT RUN, exit 1.
here=$(cd "$(dirname "$0")" && pwd -P)
command -v blood >/dev/null 2>&1 || PATH="$HOME/.blood/bin:$PATH"
tmp=$(mktemp -d "${TMPDIR:-/tmp}/repro.XXXXXX") || { echo "COULD NOT RUN: no temporary folder"; exit 1; }
trap 'rm -rf "$tmp"' EXIT
try() {   # try FORM: the output of `blood test` on that form, in a folder of its own
    mkdir -p "$tmp/$1/probe/src"
    cp "$here/workspace.blood" "$tmp/$1/" && cp "$here/probe/package.blood" "$tmp/$1/probe/" &&
        cp "$here/forms/$1.blood" "$tmp/$1/probe/src/probe.blood" || return 1
    (cd "$tmp/$1" && BLOOD_NO_VERDICT_CACHE=1 blood test probe </dev/null 2>&1)
}
mkdir -p "$tmp/v" && cp "$here/workspace.blood" "$tmp/v/"
echo "$(cd "$tmp/v" && blood --version), $(uname -sm)"
control=$(try in-a-function)
echo "in-a-function: $(echo "$control" | tail -1)"
case "$control" in
    *"executed=1 passed=1 failed=0 skipped=0 refused=0"*) ;;
    *) echo "$control"; echo "COULD NOT RUN: the form that should pass did not"; exit 1 ;;
esac
fault=$(try in-the-test)
echo "in-the-test:   $(echo "$fault" | tail -1)"
echo "$fault" | grep -F -A 2 'rejected emit'
case "$fault" in
    *"multiple definition of local value named 'cfa_"*"executed=0"*"refused=1"*) echo "REPRODUCED"; exit 0 ;;
    *"executed=1 passed=1 failed=0 skipped=0 refused=0"*) echo "NOT REPRODUCED"; exit 0 ;;
esac
echo "$fault"
echo "COULD NOT RUN: the test was neither refused in this way nor passed"
exit 1
