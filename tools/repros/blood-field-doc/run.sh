#!/bin/sh
# One deriver reads the doc comment of the same field three ways. Prints what each test saw.
# Ends in REPRODUCED (the comment is empty off the target) or NOT REPRODUCED; exit 0 for both.
cd "$(dirname "$0")" || exit 1
command -v blood >/dev/null 2>&1 || PATH="$HOME/.blood/bin:$PATH"
echo "$(blood --version), $(uname -sm)"
out=$(BLOOD_NO_VERDICT_CACHE=1 blood test probe </dev/null 2>&1)
counts=$(echo "$out" | grep -E 'executed=[0-9]+ ' | tail -1)
echo "$out" | grep -F ' != '
echo "$counts"
case "$counts" in
    *"executed=3 passed=3 "*) echo "NOT REPRODUCED"; exit 0 ;;
esac
if echo "$out" | grep -qF 'camera="" " != '; then echo "REPRODUCED"; exit 0; fi
echo "$out"
echo "COULD NOT RUN: the probe did not build or its tests did not say either way"
exit 1
