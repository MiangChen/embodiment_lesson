set -e
"$BL" -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$F/viewroom.py" -- "$@" > "$F/views-$1.log" 2>&1 || { tail -22 "$F/views-$1.log"; exit 1; }
tail -10 "$F/views-$1.log"
