set -eu
"$BL" -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$F/$1.py" > "$F/$1.log" 2>&1 || { tail -25 "$F/$1.log"; exit 1; }
tail -28 "$F/$1.log"
