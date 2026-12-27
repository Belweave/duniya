#!/bin/sh
# compare.sh A B
#
# Two hash files of the headless program: prints `same: 100 of 100`, or the first tick whose hash
# differs and the window of ticks in which the two runs parted. Two dumps (`headless --dump TICK`):
# prints every line that differs, which names the walker or the body and the value.
#
# Exit 0 only when the two are the same and whole. 1: they differ. 2: a file is missing, empty,
# short, or of another kind. 3: the two runs did not read the same tape.
if [ $# -ne 2 ]; then echo "usage: compare.sh A B" >&2; exit 2; fi
for f in "$1" "$2"; do
    [ -f "$f" ] || { echo "compare: $f is not there" >&2; exit 2; }
    [ -s "$f" ] || { echo "compare: $f is empty" >&2; exit 2; }
done

kind() {
    case $(head -n 1 "$1") in
        "# duniya sim hashes v1") echo hashes ;;
        "dump tick "*) echo dump ;;
        *) echo unknown ;;
    esac
}
ka=$(kind "$1"); kb=$(kind "$2")
if [ "$ka" = unknown ] || [ "$ka" != "$kb" ]; then
    echo "compare: $1 is $ka and $2 is $kb" >&2; exit 2
fi

if [ "$ka" = dump ]; then
    # Line by line. Every line that differs is shown, at most forty of them.
    awk -v A="$1" -v B="$2" '
        FNR == NR { a[FNR] = $0; na = FNR; next }
        {
            nb = FNR
            if ((FNR in a) && a[FNR] == $0) next
            bad++
            if (bad <= 40) { print "line " FNR ":"; print "  A " ((FNR in a) ? a[FNR] : "(none)"); print "  B " $0 }
        }
        END {
            if (na != nb) { print "DIFFERENT: " A " has " na " lines and " B " has " nb; exit 1 }
            if (bad > 0) { print "DIFFERENT: " bad " of " na " lines"; exit 1 }
            print "same: " na " of " na " lines"
        }' "$1" "$2"
    exit $?
fi

awk -v A="$1" -v B="$2" '
    function fail(code, text) { print text; status = code; exit code }
    FNR == 1 { file++ }
    /^# tape / { tape[file] = $3; ticks[file] = $5; every[file] = $7; next }
    /^#/ { if ($0 ~ /PLANTED FAULT/) planted[file] = $0; if ($0 ~ /sleeping off|no game half|room level/) mode[file] = mode[file] " " $0; next }
    $1 == "final" { final[file] = $2; next }
    /^[0-9]+ [0-9a-f]+$/ { n[file]++; tick[file, n[file]] = $1; hash[file, n[file]] = $2; next }
    { odd[file] = $0 }
    END {
        if (status) exit status
        from = (mode[1] ~ /room level/) ? " --room level < tape/level.tape" : " < tape/world.tape"
        name[1] = A; name[2] = B
        for (f = 1; f <= 2; f++) {
            if (planted[f] != "") print "note: " name[f] " says: " planted[f]
            if (f in odd) fail(2, "compare: " name[f] " has a line that is no hash: " odd[f])
            if (!(f in tape) || every[f] + 0 == 0) fail(2, "compare: " name[f] " has no tape line")
            want[f] = int(ticks[f] / every[f])
            if (n[f] + 0 != want[f]) fail(2, "compare: " name[f] " is short: " (n[f] + 0) " hashes, and " ticks[f] " ticks every " every[f] " make " want[f])
            if (!(f in final)) fail(2, "compare: " name[f] " is short: it has no final line")
        }
        if (tape[1] != tape[2]) fail(3, "compare: the two runs read different tapes: " tape[1] " and " tape[2])
        if (ticks[1] != ticks[2] || every[1] != every[2]) fail(2, "compare: the two runs are not of the same length or spacing")
        if (mode[1] != mode[2]) fail(2, "compare: the two runs are not of the same world:" mode[1] " /" mode[2])
        for (i = 1; i <= n[1]; i++) {
            if (tick[1, i] != tick[2, i]) fail(2, "compare: hash " i " is of tick " tick[1, i] " in one file and " tick[2, i] " in the other")
            if (hash[1, i] != hash[2, i]) {
                print "DIFFERENT at tick " tick[1, i] ": " hash[1, i] " and " hash[2, i]
                print "same: " (i - 1) " of " n[1] " before it. The runs parted after tick " (tick[1, i] - every[1]) " and by tick " tick[1, i] "."
                if (every[1] > 1) print "next, on each machine: build/headless --every 1 --ticks " tick[1, i] from ", and compare; then --dump TICK at the tick that names, and compare the dumps."
                else print "next, on each machine: build/headless --dump " tick[1, i] from ", and compare the dumps."
                status = 1; exit 1
            }
        }
        if (final[1] != final[2]) fail(1, "DIFFERENT: every hash is the same and the final lines are not: " final[1] " and " final[2])
        print "same: " n[1] " of " n[1]
    }' "$1" "$2"
