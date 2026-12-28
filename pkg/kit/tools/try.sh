#!/bin/sh
# A stranger's trial of a new game: tools/try.py says what it does and what its words are. About a minute with a program that is built (DUNIYA_BIN)
# and --quick; three with an app and a build. No window, no sound.
exec python3 -B "$(dirname "$0")/try.py" "$@"
