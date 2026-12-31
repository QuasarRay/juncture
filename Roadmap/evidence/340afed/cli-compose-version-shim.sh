#!/bin/sh
if [ "$1" = "--version" ] && [ "$2" = "--short" ]; then
  printf '%s\n' '2.27.0'
  exit 0
fi
printf '%s\n' 'This test shim only supports the version probe.' >&2
exit 127
