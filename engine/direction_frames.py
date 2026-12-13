"""Prepare a numbered contact sheet of locally registered video sources."""
import base64
import io
import json
import math
import subprocess
import sys

from PIL import Image, ImageDraw
from engine.media_tools import resolve_tools


def contact_sheet(sources):
    tools = resolve_tools()
    if not 1 <= len(sources) <= 24:
        raise ValueError("動画は1〜24本を選んでください。")
    columns = 4
    tile_width, tile_height = 256, 166
    samples = []
    tiles = []
    per_source = min(7, 24 // len(sources))
    restrict = ["-protocol_whitelist", "file,pipe", "-format_whitelist", "mov,matroska,webm"]
    for index, source in enumerate(sources, 1):
        file = source["path"]
        data = subprocess.check_output([
            tools["ffprobe"], "-v", "error", *restrict, "-select_streams", "V:0",
            "-show_entries", "stream=duration", "-of", "json", file
        ], timeout=30)
        stream = json.loads(data)["streams"][0]
        duration = min(float(source["durationSec"]), float(stream.get("duration", source["durationSec"])))
        if not math.isfinite(duration) or duration <= 0:
            raise ValueError("Invalid duration")
        count = min(per_source, max(1, math.ceil(duration / 3)))
        for sample_index in range(count):
            # The first frame also exists in a one-frame clip.
            last = max(0, duration - min(1, duration / 2))
            at = last * sample_index / (count - 1) if count > 1 else 0
            args = [tools["ffmpeg"], "-nostdin", "-v", "error", *restrict, "-ss", f"{at:.6f}",
                    "-i", file, "-map", "0:V:0", "-frames:v", "1", "-vf",
                    "scale=256:144:force_original_aspect_ratio=decrease", "-threads", "1",
                    "-c:v", "mjpeg", "-f", "image2pipe", "pipe:1"]
            raw = subprocess.check_output(args, timeout=30)
            if not raw:
                # A variable-frame-rate source can end before its advertised duration.
                continue
            sample_id = len(samples) + 1
            with Image.open(io.BytesIO(raw)) as frame:
                tile = Image.new("RGB", (tile_width, tile_height), "#151515")
                tile.paste(frame, ((tile_width - frame.width) // 2, (144 - frame.height) // 2))
            ImageDraw.Draw(tile).text((8, 145), f"#{sample_id}   VIDEO {index}   {at:.2f}s",
                                      fill="white", font_size=16)
            tiles.append(tile)
            samples.append(dict(id=sample_id, source=index, at=round(at, 6), duration=duration))
        if not any(sample["source"] == index for sample in samples):
            raise ValueError("No video frame available")
    width = min(columns, len(tiles))
    sheet = Image.new("RGB", (tile_width * width, tile_height * math.ceil(len(tiles) / width)), "#151515")
    for n, tile in enumerate(tiles):
        sheet.paste(tile, (n % width * tile_width, n // width * tile_height))
    output = io.BytesIO()
    sheet.save(output, format="JPEG", quality=85)
    return dict(samples=samples, image=base64.b64encode(output.getvalue()).decode("ascii"))


if __name__ == "__main__":
    try:
        print(json.dumps(contact_sheet(json.load(sys.stdin))))
    except (OSError, ValueError, KeyError, IndexError, subprocess.SubprocessError):
        sys.exit("素材から構成用のコマを取得できませんでした。")
