"""Prepare a numbered contact sheet of locally registered video sources."""
import base64
import io
import json
import math
import subprocess
import sys

from PIL import Image, ImageDraw
from engine.media_tools import resolve_tools


def contact_sheet(sources, highlights=False):
    tools = resolve_tools()
    if not 1 <= len(sources) <= 24:
        raise ValueError("動画は1〜24本を選んでください。")
    columns = 4
    tile_width, tile_height = 256, 166
    scans = []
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
        last = max(0, duration - min(1, duration / 2))
        if highlights:
            from engine.highlight_candidates import discover
            audio = subprocess.check_output([tools["ffprobe"], "-v", "error", *restrict,
                    "-select_streams", "a:0", "-show_entries", "stream=index", "-of", "csv=p=0", file],
                    timeout=30).strip()
            moments, report = discover(tools["ffmpeg"], file, duration, bool(audio), per_source)
            scans.append(dict(source=index, **report))
        else:
            moments = [(last*i/(count-1) if count > 1 else 0, None) for i in range(count)]
        for at, evidence in moments:
            # The first frame also exists in a one-frame clip.
            frame = read_frame(tools["ffmpeg"], file, at, restrict)
            if frame is None:
                continue
            sample_id = len(samples) + 1
            tile = Image.new("RGB", (tile_width, tile_height), "#151515")
            tile.paste(frame, ((tile_width-frame.width)//2, (144-frame.height)//2))
            ImageDraw.Draw(tile).text((8, 145), f"#{sample_id}   VIDEO {index}   {at:.2f}s",
                                      fill="white", font_size=16)
            tiles.append(tile)
            sample = dict(id=sample_id, source=index, at=round(at, 6), duration=duration)
            if highlights:
                neighbors = [max(0., at-1), at, max(at, min(last, at+1))]
                strip = Image.new("RGB", (3*tile_width, 144), "#151515")
                actual = []
                for col, t in enumerate(neighbors):
                    picture = frame if t == at else read_frame(tools["ffmpeg"], file, t, restrict)
                    if picture is None:
                        picture, t = frame, at
                    strip.paste(picture, (col*tile_width+(tile_width-picture.width)//2,
                                          (144-picture.height)//2))
                    actual.append(round(t, 6))
                sample.update(contextImage=jpeg(strip), contextTimes=actual)
                if evidence is not None:
                    sample["highlight"] = evidence
            samples.append(sample)
        if not any(sample["source"] == index for sample in samples):
            raise ValueError("No video frame available")
    width = min(columns, len(tiles))
    sheet = Image.new("RGB", (tile_width * width, tile_height * math.ceil(len(tiles) / width)), "#151515")
    for n, tile in enumerate(tiles):
        sheet.paste(tile, (n % width * tile_width, n // width * tile_height))
    result = dict(samples=samples, image=jpeg(sheet))
    if highlights:
        result["scans"] = scans
    return result


def jpeg(image):
    output = io.BytesIO()
    image.save(output, format="JPEG", quality=85)
    return base64.b64encode(output.getvalue()).decode("ascii")


def read_frame(ffmpeg, file, at, restrict):
    raw = subprocess.check_output([ffmpeg, "-nostdin", "-v", "error", "-threads", "2",
          *restrict, "-ss", f"{at:.6f}", "-i", file, "-map", "0:V:0", "-frames:v", "1",
          "-vf", "scale=256:144:force_original_aspect_ratio=decrease,format=yuvj420p", "-threads", "1",
          "-c:v", "mjpeg", "-f", "image2pipe", "pipe:1"], timeout=30)
    if raw:
        with Image.open(io.BytesIO(raw)) as frame:
            return frame.convert("RGB")
    return None


if __name__ == "__main__":
    try:
        request = json.load(sys.stdin)
        if isinstance(request, dict):
            if request.get("highlights") is not True:
                raise ValueError("Invalid analysis request")
            result = contact_sheet(request["sources"], highlights=True)
        else:
            result = contact_sheet(request)
        print(json.dumps(result))
    except (OSError, ValueError, KeyError, IndexError, subprocess.SubprocessError):
        sys.exit("素材から構成用のコマを取得できませんでした。")
