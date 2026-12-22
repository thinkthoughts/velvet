#!/bin/bash
# Run one command as an unprivileged user with no network and a clean environment. Needs root.
# usage: run.py ... --wrap "offline.sh USER TOOLCHAIN_BIN"
user=$1 bin=$2; shift 2
exec unshare -n setpriv --reuid="$user" --regid="$user" --clear-groups \
  env -i HOME="$(getent passwd "$user" | cut -d: -f6)" LANG=C.UTF-8 PATH="$bin:/usr/bin:/bin" "$@"
