#!/bin/sh
# Install this Mac's tested runtime and register its selected-text Service.
set -eu
umask 077
root=$(cd "$(dirname "$0")/../.." && pwd)
apps="$HOME/Applications"
dest="$apps/指示で動画編集.app"
mkdir -p "$apps"
if [ ! -x "$root/.venv/bin/python" ]; then
    echo "インストールには編集環境のPythonが必要です。" >&2
    exit 1
fi
if [ -e "$dest" ] && [ "$(/usr/libexec/PlistBuddy -c 'Print :CFBundleIdentifier' "$dest/Contents/Info.plist" 2>/dev/null)" != "local.aivideostudio.direction" ]; then
    echo "同じ名前の別のアプリがあるためインストールできません。" >&2
    exit 1
fi
stage=$(mktemp -d "$apps/.aivs-install.XXXXXXXX")
trap 'rm -rf "$stage"' EXIT
bundle="$stage/指示で動画編集.app"
runtime="$bundle/Contents/Resources/editor"
mkdir -p "$bundle/Contents/MacOS" "$runtime/apps/local-editor" "$runtime/packages" "$runtime/engine" "$runtime/tools"
cp "$root/apps/mac-launcher/Info.plist" "$bundle/Contents/Info.plist"
/usr/bin/swiftc -O -swift-version 5 -parse-as-library "$root/apps/mac-launcher/main.swift" -o "$bundle/Contents/MacOS/DirectionLauncher"
cp -p "$root/start-mac.command" "$runtime/"
rsync -a --exclude='*.test.mjs' --exclude='*acceptance.mjs' --exclude='*.md' "$root/apps/local-editor/" "$runtime/apps/local-editor/"
rsync -a --exclude='*.test.mjs' "$root/packages/" "$runtime/packages/"
rsync -a --include='/' --exclude='test_*' --include='*.py' --exclude='*' "$root/engine/" "$runtime/engine/"
cp "$root/tools/"*.mjs "$runtime/tools/"
mkdir -p "$runtime/prototypes/audio"
cp "$root/prototypes/audio/mix_audio.py" "$runtime/prototypes/audio/"
# Reuse the same local interpreter and installed media libraries, without a download.
"$root/.venv/bin/python" -m venv --without-pip "$runtime/.venv"
site=$("$root/.venv/bin/python" -c 'import sysconfig; print(sysconfig.get_path("purelib"))')
target=$("$runtime/.venv/bin/python" -c 'import sysconfig; print(sysconfig.get_path("purelib"))')
for package in PIL numpy fontTools; do cp -cR "$site/$package" "$target/"; done
(cd "$runtime" && PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -c 'import PIL.Image, numpy, fontTools, engine.render_saved_project, engine.preview_saved_clip')
codesign --force --sign - "$bundle"
codesign --verify "$bundle"
backup=""
if [ -d "$dest" ]; then
    backups="$HOME/Library/Application Support/AI VIDEO STUDIO/launcher-backups"
    mkdir -p "$backups"
    backup=$(mktemp -d "$backups/prior.XXXXXXXX")
    mv "$dest" "$backup/"
fi
if ! mv "$bundle" "$dest"; then
    if [ -n "$backup" ]; then mv "$backup/指示で動画編集.app" "$dest"; fi
    exit 1
fi
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$dest"
/System/Library/CoreServices/pbs -update
