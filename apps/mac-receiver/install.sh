#!/bin/sh
# Per-user, outbound-only receiver. Authentication is supplied separately in config.json.
set -eu
umask 077
src=$(cd "$(dirname "$0")" && pwd)
dir="$HOME/Library/Application Support/AI VIDEO STUDIO/remote-edit"
label=local.aivideostudio.remote-edit
plist="$HOME/Library/LaunchAgents/$label.plist"
domain="gui/$(id -u)"
node=$(command -v node)
mkdir -p "$dir" "$HOME/Library/LaunchAgents"
chmod 700 "$dir"
touch "$dir/last-errors.log"
chmod 600 "$dir/last-errors.log"
"$node" "$src/receiver.mjs" --check-config
stage=$(mktemp -d "$dir/install.XXXXXXXX")
trap 'rm -rf "$stage"' EXIT
cp "$src/receiver.mjs" "$stage/receiver.mjs"
/usr/bin/plutil -create xml1 "$stage/service.plist"
/usr/bin/plutil -insert Label -string "$label" "$stage/service.plist"
/usr/bin/plutil -insert ProgramArguments -xml '<array/>' "$stage/service.plist"
/usr/bin/plutil -insert ProgramArguments.0 -string "$node" "$stage/service.plist"
/usr/bin/plutil -insert ProgramArguments.1 -string "$dir/receiver.mjs" "$stage/service.plist"
/usr/bin/plutil -insert StartInterval -integer 30 "$stage/service.plist"
/usr/bin/plutil -insert RunAtLoad -bool true "$stage/service.plist"
/usr/bin/plutil -insert StandardErrorPath -string "$dir/last-errors.log" "$stage/service.plist"
/usr/bin/plutil -lint "$stage/service.plist"
backup=""
if [ -e "$plist" ] || [ -e "$dir/receiver.mjs" ]; then
  backup=$(mktemp -d "$dir/prior.XXXXXXXX")
  if [ -e "$plist" ]; then cp -p "$plist" "$backup/service.plist"; fi
  if [ -e "$dir/receiver.mjs" ]; then cp -p "$dir/receiver.mjs" "$backup/receiver.mjs"; fi
fi
if launchctl print "$domain/$label" >/dev/null 2>&1; then launchctl bootout "$domain/$label"; fi
mv "$stage/receiver.mjs" "$dir/receiver.mjs"
mv "$stage/service.plist" "$plist"
if ! launchctl bootstrap "$domain" "$plist"; then
  if [ -n "$backup" ] && [ -f "$backup/receiver.mjs" ]; then cp -p "$backup/receiver.mjs" "$dir/receiver.mjs"; fi
  if [ -n "$backup" ] && [ -f "$backup/service.plist" ]; then cp -p "$backup/service.plist" "$plist"; launchctl bootstrap "$domain" "$plist"; fi
  exit 1
fi
