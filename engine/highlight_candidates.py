"""Search a local recording for short, distinctive visual or audible changes."""
import math
import re
import subprocess

import numpy as np

from engine.local_signals import AUDIO_RATE, INPUT_OPTIONS, WIDTH, HEIGHT

STEP = 0.5
LONG_SECONDS = 90
MAX_SECONDS = 14400


def _decode(ffmpeg, path, args, duration, *, keyframes=False, info=False):
    command = [ffmpeg, '-hide_banner', '-nostdin', '-nostats', '-loglevel',
               'info' if info else 'error', '-threads', '2', '-filter_threads', '1',
               *INPUT_OPTIONS]
    if keyframes:
        command += ['-skip_frame', 'nokey']
    command += ['-t', str(duration), '-i', str(path), *args, 'pipe:1']
    return subprocess.run(command, capture_output=True, check=True,
                          timeout=max(90, min(1500, duration + 30)))


def _video(ffmpeg, path, duration, keyframes):
    # select retains the timestamp of each decoded I-frame, including VFR sources.
    sample_filter = (r"select=isnan(prev_selected_t)+gte(t-prev_selected_t\,0.49)"
                     if keyframes else 'fps=2:start_time=0:eof_action=pass')
    proc = _decode(ffmpeg, path, ['-map', '0:V:0', '-an', '-vf',
                   f'{sample_filter},scale={WIDTH}:{HEIGHT}:flags=area,format=gray,showinfo',
                   '-fps_mode', 'passthrough', '-threads', '1', '-f', 'rawvideo'],
                   duration, keyframes=keyframes, info=True)
    times = np.array([float(t) for t in re.findall(rb'\bn:\s*\d+\s+pts:\s*-?\d+\s+pts_time:([^\s]+)',
                                                   proc.stderr)])
    frames = np.frombuffer(proc.stdout, np.uint8).reshape((-1, HEIGHT * WIDTH))
    if len(times) != len(frames):
        raise ValueError('映像の解析時刻を確認できません。')
    return times, frames


def _local_novelty(values):
    # Centered six-second context on either side. Constant music and sustained
    # camera movement have little positive deviation from their surroundings.
    padded = np.pad(values, 12, mode='edge')
    nearby = np.lib.stride_tricks.sliding_window_view(padded, 25)
    return np.maximum(0, values - np.median(nearby, axis=1))


def _visual_signal(times, frames, bins):
    change = np.zeros(len(frames))
    for begin in range(1, len(frames), 256):
        end = min(begin + 256, len(frames))
        delta = np.abs(frames[begin:end].astype(np.int16) - frames[begin-1:end-1])
        change[begin:end] = .55 * delta.mean(axis=1) + .45 * np.percentile(delta, 90, axis=1)
    # Measure novelty on real frame samples, not in the empty gaps between I-frames.
    magnitude = np.maximum(0, _local_novelty(change) - 2.5)
    signal = magnitude / (magnitude + 24)
    out = np.zeros(bins)
    np.maximum.at(out, np.clip(np.rint(times / STEP).astype(int), 0, bins-1), signal)
    return out


def _audio_signal(ffmpeg, path, duration, bins):
    # Preserve timestamps for late-starting audio tracks. Each RMS block is 0.5s.
    raw = _decode(ffmpeg, path, ['-vn', '-map', '0:a:0', '-ac', '1', '-af',
                  f'aresample={AUDIO_RATE}:async=1:first_pts=0', '-ar', str(AUDIO_RATE),
                  '-f', 's16le'], duration).stdout
    samples = np.frombuffer(raw, dtype='<i2')
    block = int(AUDIO_RATE * STEP)
    levels = np.zeros(bins)
    for begin in range(0, min(bins, math.ceil(len(samples)/block)), 256):
        end = min(begin + 256, bins, len(samples)//block)
        if end > begin:
            chunk = samples[begin*block:end*block].astype(np.float32).reshape(-1, block)
            levels[begin:end] = np.sqrt(np.mean(chunk*chunk, axis=1)) / 32768
    last = len(samples)//block
    if last < bins and len(samples)%block:
        tail = samples[last*block:].astype(np.float32)
        levels[last] = np.sqrt(np.mean(tail*tail)) / 32768
    # Ignore sub-audible encoding noise, distinguishing an onset from sustained gain.
    db = 20 * np.log10(np.maximum(levels, .0001))
    rise = np.maximum(0, _local_novelty(db) - 3)
    return rise / (rise + 12) * np.clip((db + 55)/25, 0, 1)


def _choose_moments(times, frames, visual, audio, duration, budget):
    scores = visual if audio is None else (
        np.maximum(visual, .9*audio) + .15*np.minimum(visual, audio)*(1-np.maximum(visual, audio)))
    top = []
    separation = min(12, max(2.5, duration / (budget*6)))
    event_limit = budget - int(budget >= 4)
    ranked = np.argsort(-scores, kind='stable')
    ranked = ranked[scores[ranked] >= .13]
    # Nominate the strongest actual event in each portion of the recording.
    # Visit those nominees in score order, then fill empty slots globally.
    by_region = {}
    for idx in ranked:
        region = min(event_limit-1, int(idx*STEP*event_limit/duration))
        by_region.setdefault(region, idx)
    nominees = list(by_region.values())
    fingerprints = []
    for idx in [*nominees, *ranked]:
        if len(top) >= event_limit:
            break
        at = idx*STEP
        if any(abs(at-t) < separation for t, _ in top):
            continue
        near = int(np.argmin(np.abs(times-at)))
        fingerprint = frames[near].astype(float)
        if visual[idx] >= .13 and (audio is None or audio[idx] < .13):
            if any(np.abs(fingerprint-other).mean() < 5 for other in fingerprints):
                continue
        fingerprints.append(fingerprint)
        top.append((at, dict(score=round(float(scores[idx]), 4),
                             visual=round(float(visual[idx]), 4),
                             audio=None if audio is None else round(float(audio[idx]), 4))))
    anchor_limit = min(budget, max(len(top) + 1, 3))
    last = max(0., duration-min(.5,duration/2))
    # A context-only sample covers the widest unsampled region.
    anchors = list(np.linspace(0, last, 2*budget+1))
    while len(top) < anchor_limit:
        if top:
            at = max(anchors, key=lambda x:min(abs(x-t) for t, _ in top))
            if min(abs(at-t) for t, _ in top) < separation:
                break
        else:
            at = 0. if budget > 1 or duration < 2 else last/2
        top.append((float(at), None))
    return top


def discover(ffmpeg, path, duration, has_audio, budget):
    if not 0 < duration <= MAX_SECONDS:
        raise ValueError('見どころの全編解析は4時間以内の素材に対応しています。')
    keyframes = duration > LONG_SECONDS
    times, frames = _video(ffmpeg, path, duration, keyframes)
    gaps = np.diff(np.r_[0, times, duration])
    if keyframes and (len(times) < 2 or gaps.max() > 3):
        keyframes = False
        times, frames = _video(ffmpeg, path, duration, False)
    if not len(times):
        # Fractional still clips can have no frame at a half-second sample boundary.
        if duration >= STEP:
            raise ValueError('見どころの全編解析で映像コマを取得できませんでした。')
        return [(0., None)], {'mode':'single-frame','frames':0,'durationSec':duration}
    bins = max(1, math.ceil(duration/STEP))
    visual = _visual_signal(times, frames, bins)
    audio = _audio_signal(ffmpeg, path, duration, bins) if has_audio else None
    top = _choose_moments(times, frames, visual, audio, duration, budget)
    return sorted(top), {'mode':'keyframes' if keyframes else '2fps', 'frames':len(times),
                         'durationSec':duration,'firstSec':float(times[0]),'lastSec':float(times[-1]),
                         'maxGapSec':round(float(np.diff(np.r_[0,times,duration]).max()),3),
                         'audioStepSec':STEP if has_audio else None}
