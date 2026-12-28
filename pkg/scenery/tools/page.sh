#!/bin/sh
# page.sh [FOLDER [CELL]]: builds the test page of pkg/scenery and draws it off screen into FOLDER/page.png (default out/scenery): every surface and every
# effect on a small stage of its own, or only the one named. No window. With `cost` as CELL: no picture, but what
# each effect adds to a frame, in milliseconds (then by tools/quiet.sh run, on a machine that does nothing else). Run from the repository's root; by tools/turn.py where another works too.
set -e
folder=${1:-out/scenery}
mkdir -p bin
blood build scenery.page.main -o bin/scenery-page
bin/scenery-page "$folder" ${2:+"$2"}
