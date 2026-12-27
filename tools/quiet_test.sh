#!/bin/sh
# Holds tools/quiet.sh to what its header says, with a sign of its own. About 20 seconds. Ends "quiet: GREEN" or RED.
q=$(cd "$(dirname "$0")" && pwd)/${1:-quiet.sh}
dir=$(mktemp -d) || exit 2; trap 'rm -rf "$dir"' EXIT
export DUNIYA_QUIET_SIGN="$dir/sign" DUNIYA_QUIET_LOAD=9999 DUNIYA_QUIET_CHIP=101
bad=0; ok() { if [ "$2" = "$3" ]; then echo "ok: $1"; else echo "NO: $1: $2, wanted $3"; bad=1; fi; }
now() { date +%s; }

a=$(now); sh "$q" wait; ok "with no sign up nobody waits" $(( $(now) - a < 3 )) 1
sh "$q" run sh -c 'exit 7' 2>/dev/null; ok "the command's own exit code comes back" $? 7
ok "the sign is down after it" "$(ls "$dir")" ""
sh "$q" run sleep 5 2>/dev/null & sleep 1; a=$(now); sh "$q" wait 2>/dev/null; ok "the others wait while one is timed" $(( $(now) - a >= 3 )) 1; wait
sh "$q" run sh -c "echo a >>$dir/o; sleep 2; echo b >>$dir/o" 2>/dev/null & sleep 1
sh "$q" run sh -c "echo c >>$dir/o" 2>/dev/null; wait; ok "two runs go one after the other" "$(tr -d '\n' <"$dir/o")" abc; rm -f "$dir/o"
mkdir "$dir/sign"; sleep 0 & p=$!; wait; echo "$p $(now)" >"$dir/sign/owner"; a=$(now); sh "$q" wait; ok "a sign whose owner is dead holds nobody" $(( $(now) - a < 3 )) 1
mkdir "$dir/sign"; echo "$$ $(( $(now) - 999 ))" >"$dir/sign/owner"; a=$(now); sh "$q" wait; ok "an old sign holds nobody" $(( $(now) - a < 3 )) 1
DUNIYA_QUIET_LOAD=-1 DUNIYA_QUIET_PATIENCE=2 sh "$q" run touch "$dir/ran" 2>/dev/null; ok "never quiet: 75" $? 75; ok "and nothing was run" "$([ -e "$dir/ran" ] && echo ran)" ""
[ $bad = 0 ] && echo "quiet: GREEN" || { echo "quiet: RED"; exit 1; }
