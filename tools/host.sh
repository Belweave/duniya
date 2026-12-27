#!/bin/sh
# The kind of machine this is, as the files of recorded results and the receipts name it: macos-arm64, linux-x86_64.
# Never its network name: that often holds a person's. DUNIYA_HOST wins, to tell two machines of one kind apart.
[ -n "${DUNIYA_HOST:-}" ] && { echo "$DUNIYA_HOST"; exit 0; }
case "$(uname -s)" in Darwin) system=macos ;; *) system=$(uname -s | tr '[:upper:]' '[:lower:]') ;; esac
echo "$system-$(uname -m)"
