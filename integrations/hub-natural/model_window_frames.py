"""Opt-in local frame provider for fixed HUB NATURAL model windows.

No network, persistence, inference or publication. Caller must authorize the
private host/root and verify the frozen evaluation plan before calling.
"""
import base64
import math
import re
import subprocess

from pipeline import Hold, resolve_media, sha_file

_WIDTH, _HEIGHT = 256, 144
_FRAME_BYTES = _WIDTH * _HEIGHT * 3
_RESTRICT = ['-protocol_whitelist', 'file,pipe', '-format_whitelist', 'mov,matroska,webm']


def _command(args):
    try:
        result = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, timeout=30, check=False)
    except (OSError, subprocess.SubprocessError):
        raise Hold('WINDOW_FRAME_COMMAND_FAILED') from None
    if result.returncode:
        raise Hold('WINDOW_FRAME_COMMAND_FAILED')
    return result


def extract_window_strip(root, relative, window, *, ffmpeg='ffmpeg'):
    """Return JPEG base64 and observed normalized presentation timestamps.

    Reject absent/repeated/out-of-window frames rather than substituting a
    neighbor. Timestamp tolerance is 250 ms; this is sampling, not localization.
    The private host must prevent concurrent writers to the original; pre/post
    SHA checks detect ordinary changes but are not an adversarial race defense.
    """
    def number(v):
        return type(v) in (int, float) and 0 <= v <= 14400 and math.isfinite(v)
    if not isinstance(window, dict):
        raise Hold('WINDOW_FRAME_INPUT_INVALID')
    digest, start, end = (window.get(k) for k in ('sourceSha256', 'start', 'end'))
    if (not isinstance(digest, str) or not re.fullmatch(r'[0-9a-f]{64}', digest)
            or not number(start) or not number(end)
            or not 0 <= start < end <= 14400 or end-start > 120):
        raise Hold('WINDOW_FRAME_INPUT_INVALID')
    try:
        path = resolve_media(root, relative)
        if sha_file(path) != digest:
            raise Hold('WINDOW_FRAME_SHA_MISMATCH')
        requested = [start + (end-start)*f for f in (.25, .5, .75)]
        frames, observed = [], []
        for at in requested:
            # Reuse the editor's restricted local FFmpeg/256x144 sampling approach.
            # copyts/start_at_zero keeps the normalized presentation timeline.
            result = _command([ffmpeg, '-nostdin', '-hide_banner', '-loglevel', 'info',
                '-copyts', '-start_at_zero', *_RESTRICT, '-ss', f'{at:.9f}', '-i', str(path),
                '-map', '0:V:0', '-frames:v', '1', '-an', '-sn', '-dn',
                '-vf', 'scale=256:144:force_original_aspect_ratio=decrease,'
                       'pad=256:144:(ow-iw)/2:(oh-ih)/2,showinfo',
                '-threads', '1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', 'pipe:1'])
            pts = re.findall(rb'\bn:\s*0\s+pts:\s*-?\d+\s+pts_time:([^\s]+)', result.stderr)
            if len(result.stdout) != _FRAME_BYTES or len(pts) != 1:
                raise Hold('WINDOW_FRAME_MISSING')
            actual = float(pts[0])
            if (not math.isfinite(actual) or not start < actual < end
                    or abs(actual-at) > .25 or (observed and actual <= observed[-1])):
                raise Hold('WINDOW_FRAME_TIME_UNVERIFIED')
            frames.append(result.stdout)
            observed.append(actual)
        if sha_file(path) != digest:
            raise Hold('WINDOW_FRAME_SHA_MISMATCH')
        # Pack three equally sized tiles without temporary images or Pillow.
        stride = _WIDTH*3
        rgb = b''.join(frame[y*stride:(y+1)*stride] for y in range(_HEIGHT) for frame in frames)
        # JPEG encoder receives only synthetic/authorized frame bytes through stdin.
        try:
            jpeg = subprocess.run([ffmpeg, '-hide_banner', '-loglevel', 'error',
                '-protocol_whitelist', 'pipe', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                '-s', f'{_WIDTH*3}x{_HEIGHT}', '-i', 'pipe:0', '-frames:v', '1',
                '-threads', '1', '-c:v', 'mjpeg', '-f', 'image2pipe', 'pipe:1'],
                input=rgb, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30, check=False)
        except (OSError, subprocess.SubprocessError):
            raise Hold('WINDOW_FRAME_ENCODE_FAILED') from None
        if (jpeg.returncode or not jpeg.stdout.startswith(b'\xff\xd8\xff')
                or not jpeg.stdout.endswith(b'\xff\xd9') or len(jpeg.stdout) > 3*1024*1024):
            raise Hold('WINDOW_FRAME_ENCODE_FAILED')
        return {'image': base64.b64encode(jpeg.stdout).decode('ascii'),
                'requestedTimes': requested, 'observedTimes': observed}
    except (OSError, ValueError, OverflowError):
        raise Hold('WINDOW_FRAME_INPUT_OR_READ_FAILED') from None
