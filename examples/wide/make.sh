#!/bin/sh
# Makes the world of this example from a number: land/wide.pages (200 MB), land/wide.land (its coarse body) and land/wide.way.
#   sh examples/wide/make.sh [NUMBER [KILOMETRES]]      from the engine's folder; some seconds, once the tool is built
set -e
cd "$(dirname "$0")/../.."
mkdir -p examples/wide/land bin
blood build --release stream.tool.main -o bin/streamtool
bin/streamtool world "${1:-7}" "${2:-8}" examples/wide/land/wide
