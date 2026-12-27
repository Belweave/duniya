#!/bin/sh
# Several agents share one Mac, and a time taken beside their work says nothing. This lets one of them ask the others to hold.
#
#   tools/quiet.sh run COMMAND...   puts a sign up, waits until the machine is quiet, runs COMMAND, takes the sign down.
#                                   Exit: the command's own; 75 if it never got quiet (nothing was run).
#   tools/quiet.sh wait             returns when no sign is up. Put it before a heavy command. tools/check.sh does it by itself.
#
# It asks; it stops nobody. The sign holds for MAX seconds at most and dies with the process that put it up, so a killed run
# holds nobody up. One sign at a time: a second `run` waits for the first. It never touches another program.
# Planted faults: tools/quiet_test.sh.
set -u
sign=${DUNIYA_QUIET_SIGN:-${XDG_CACHE_HOME:-$HOME/.cache}/duniya/quiet}
MAX=${DUNIYA_QUIET_MAX:-360}         # how long a sign can hold the others
PATIENCE=${DUNIYA_QUIET_PATIENCE:-240}  # how long `run` waits for the machine once its sign is up
LOAD=${DUNIYA_QUIET_LOAD:-4.0}
CHIP=${DUNIYA_QUIET_CHIP:-20}

# Up, if its owner lives and it is not too old.
up() {
    [ -f "$sign/owner" ] || { [ -d "$sign" ] && sleep 1 && [ ! -f "$sign/owner" ] && rmdir "$sign" 2>/dev/null; return 1; }
    read -r pid since <"$sign/owner" || return 1
    if kill -0 "$pid" 2>/dev/null && [ $(($(date +%s) - since)) -lt "$MAX" ]; then return 0; fi
    rm -f "$sign/owner"; rmdir "$sign" 2>/dev/null; return 1
}
hold() { said=0; while up; do [ $said = 1 ] || { echo "quiet: another run is being timed; holding (at most $MAX s)" >&2; said=1; }; sleep 2; done; }

busy() {
    if [ "$(uname)" = Darwin ]; then
        load=$(sysctl -n vm.loadavg | awk '{print $2}')
        chip=$(ioreg -r -d 1 -c IOAccelerator | grep -o '"Device Utilization %"=[0-9]*' | head -1 | cut -d= -f2)
    else load=$(cut -d' ' -f1 /proc/loadavg); chip=0; fi
    awk -v l="$load" -v m="$LOAD" -v c="${chip:-0}" -v n="$CHIP" 'BEGIN { exit !(l > m || c > n) }'
}

case "${1:-}" in
    wait) hold ;;
    run)
        shift; [ $# -gt 0 ] || { echo "quiet: run what?" >&2; exit 2; }
        mkdir -p "$(dirname "$sign")"
        until mkdir "$sign" 2>/dev/null; do hold; done
        trap 'rm -f "$sign/owner"; rmdir "$sign" 2>/dev/null' EXIT
        trap 'exit 130' INT TERM HUP
        echo "$$ $(date +%s)" >"$sign/owner"
        began=$(date +%s)
        while busy; do
            [ $(($(date +%s) - began)) -lt "$PATIENCE" ] || { echo "quiet: load $load, chip ${chip:-?}% after $PATIENCE s; nothing was run" >&2; exit 75; }
            sleep 3
        done
        echo "quiet: load $load, chip ${chip:-?}% before" >&2
        DUNIYA_QUIET_MINE=1 "$@"; code=$?
        busy; echo "quiet: load $load, chip ${chip:-?}% after" >&2
        exit $code ;;
    *) sed -n '2,13p' "$0"; exit 2 ;;
esac
