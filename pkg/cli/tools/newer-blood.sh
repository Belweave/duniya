#!/bin/sh
# A machine whose own Blood is newer than the one this engine was made with: a game loads, takes an edit, and the tools that make an app or a page
# build all the same, for the engine names its Blood to every `blood` it starts. Blood itself refuses an older pin when nobody names it
# (28 December 2026: the default moved to 0.0.26, and every finished game of an engine made with 0.0.25 would not start).
#
# The newer Blood is a stand-in in front of the real one: it refuses without BLOOD_TOOLCHAIN in the words of Blood 0.0.26, says what is missing in
# those words too, and hands on to the real one otherwise. DUNIYA_BIN names the program. The last line is GREEN or RED. About ten seconds.
# Planted faults: `python3 pkg/live/tools/plant.py names-its-blood`; and the line of pkg/ship/tools/ship.py that fills BLOOD_TOOLCHAIN taken out.
GAME=${GAME:-game/src}
. "$(dirname "$0")/answers.sh"
unset BLOOD_TOOLCHAIN DUNIYA_IMAGE_CACHE DUNIYA_IMAGE_STORE
PIN=$(sed -n 's/^ *toolchain: *"\([0-9.]*\)".*/\1/p' "$ROOT/workspace.blood")
REAL=$(command -v blood)
mkdir -p "$T/home/.blood/bin"
cat >"$T/home/.blood/bin/blood" <<S
#!/bin/sh
echo "\${BLOOD_TOOLCHAIN:-nothing}" >>"$T/named"
case "\${BLOOD_TOOLCHAIN:-}" in
    "") echo "blood: ./package.blood pins Blood $PIN, which is older than the minimum allowed checkout pin 99.0.0; raise the pin, or set BLOOD_TOOLCHAIN=$PIN" >&2; exit 2 ;;
    $PIN) [ ! -e "$T/gone" ] || { echo "blood: toolchain $PIN is not installed; run \\\`blood toolchain install $PIN\\\` (or set BLOOD_TOOLCHAIN_AUTO=1 or BLOOD_TOOLCHAIN=local)" >&2; exit 2; } ;;
esac
[ "\$BLOOD_TOOLCHAIN" != local ] || BLOOD_TOOLCHAIN=$PIN
HOME="$HOME" exec "$REAL" "\$@"
S
chmod 755 "$T/home/.blood/bin/blood"
PATH="$T/home/.blood/bin:$PATH"
ok() { if [ "$2" = yes ]; then echo "ok: $1"; else echo "NO: $1"; echo "    $3" | cut -c1-600; bad=1; fi; }
d() { (cd "$T" && "$BIN" "$@" --json 2>&1); }
fresh() { d daemon-stop >/dev/null; rm -rf "$T/.duniya" "$T/gone" "$T/named"; }
has() { case "$1" in *"$2"*) echo yes ;; *) echo no ;; esac; }

r=$(d load); ok "a game loads" "$(has "$r" '"ok":true')" "$r"
f=$(ls "$T"/game/src/*.blood | head -1); echo "// one line more" >>"$f"
r=$(d swap); ok "an edit is built and taken" "$(has "$r" '"how":"kept"')" "$r"
ok "the compiler was told $PIN each time, and nothing else" "$([ "$(sort -u "$T/named" 2>/dev/null)" = "$PIN" ] && echo yes || echo no)" "$(sort "$T/named" 2>/dev/null | uniq -c)"
fresh; : >"$T/gone"
r=$(d load); ok "one that is not installed is refused, and what to do next is the command that installs it" "$(has "${r#*\"next\"}" "blood toolchain install $PIN")" "$r"
fresh; r=$(BLOOD_TOOLCHAIN=local d load); ok "whoever has set BLOOD_TOOLCHAIN keeps the last word" "$([ "$(has "$r" '"ok":true')" = yes ] && [ "$(sort -u "$T/named")" = local ] && echo yes || echo no)" "$r $(cat "$T/named" 2>/dev/null)"
fresh
tool() { (cd "$ROOT" && HOME="$T/home" python3 -B -c 'import sys; sys.path.insert(0, "pkg/ship/tools"); import ship; r = ship.run("blood", "--version", cwd=ship.ROOT); print(r.stdout + r.stderr)' 2>&1); }
r=$(tool); ok "what makes an app and a page names it too" "$([ "$(has "$r" "blood $PIN ")" = yes ] && [ "$(sort -u "$T/named")" = "$PIN" ] && echo yes || echo no)" "$r"
rm -f "$T/named"; r=$(BLOOD_TOOLCHAIN=local tool); ok "and leaves the last word as well" "$([ "$(sort -u "$T/named" 2>/dev/null)" = local ] && echo yes || echo no)" "$r"
[ "$bad" = 0 ] && echo "GREEN: with a newer Blood on the machine every blood that is started is told $PIN" || { echo "RED: a newer Blood on the machine breaks a game made with $PIN"; exit 1; }
