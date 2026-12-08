#!/usr/bin/env bash
# Run as the existing camera-stream service account on the Raspberry Pi.
set -euo pipefail
umask 077
incoming=$(cd -- "$(dirname -- "$0")" && pwd -P)
root=$(cd -- "${1:-$HOME/PiLens}" && pwd -P)
unit=camera-stream
test "$(systemctl show "$unit" -p User --value)" = "$(id -un)"
test "$(systemctl show "$unit" -p WorkingDirectory --value)" = "$root"
systemctl show "$unit" -p ExecStart --value | grep -Fq "/usr/bin/python3 $root/camera_stream.py"
test -f "$root/camera_stream.py" && test ! -L "$root/camera_stream.py"
test ! -L "$root/pilens_ui.py"
sudo -n true
test -d "$root/.git" && git -C "$root" diff --quiet -- camera_stream.py
stage=$(mktemp -d "$root/.pilens-stage.XXXXXXXX")
mkdir -p -- "$root/.pilens-backups"
backup=$(mktemp -d "$root/.pilens-backups/release.XXXXXXXX")
printf '%s\n' "$backup"
for name in camera_stream.py pilens_ui.py pilens_recording.py pilens_wifi.py; do
 test -f "$incoming/$name" && test ! -L "$incoming/$name"
 cp -- "$incoming/$name" "$stage/$name"
 if test -f "$root/$name"; then cp -p -- "$root/$name" "$backup/$name"; fi
done
/usr/bin/python3 -m py_compile "$stage/"*.py
changed=0; verified=0
cleanup(){
 code=$?; trap - EXIT
 if ((changed && ! verified)); then
  echo "Health check failed: restoring prior PiLens." >&2
  for name in camera_stream.py pilens_ui.py pilens_recording.py pilens_wifi.py; do
   if test -f "$backup/$name";then cp -p -- "$backup/$name" "$root/$name";else rm -f -- "$root/$name";fi
  done
  sudo -n systemctl restart "$unit" || echo "Check camera-stream service after rollback." >&2
 fi
 rm -f -- "$stage/"*.py
 rmdir -- "$stage" 2>/dev/null || :
 exit "$code"
}
trap cleanup EXIT
changed=1
for name in camera_stream.py pilens_ui.py pilens_recording.py pilens_wifi.py; do
 chmod 0644 "$stage/$name"
 mv -f -- "$stage/$name" "$root/$name"
done
sudo -n systemctl restart "$unit"
/usr/bin/python3 "$incoming/verify_pilens.py"
verified=1
echo PI_DEPLOYMENT_VERIFIED
