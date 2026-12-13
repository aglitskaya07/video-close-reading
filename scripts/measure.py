#!/usr/bin/env python3
"""Measure a local soundtrack on the media clock. No cloud services."""
import argparse
import base64
import json
import math
import shutil
import subprocess as sp
import tempfile
from pathlib import Path

import numpy as np

RATE = 16000
HOP = 160
FPS = RATE // HOP


def probe(path):
    data = json.loads(sp.check_output([
        'ffprobe', '-v', 'error', '-show_entries',
        'stream=index,codec_type,start_time,duration:format=start_time,duration',
        '-of', 'json', str(path)]))
    audio = next((s for s in data['streams'] if s['codec_type'] == 'audio'), None)
    if not audio:
        raise SystemExit('No audio stream. Use visual observations and omit --metrics.')
    meta = data.get('format', {})
    offset = float(audio.get('start_time', 0)) - float(meta.get('start_time', 0))
    return max(0, offset), float(meta.get('duration', 0))


def decode(path, raw):
    sp.run(['ffmpeg', '-v', 'error', '-nostdin', '-copyts', '-start_at_zero',
            '-i', str(path), '-map', '0:a:0', '-vn', '-ac', '1',
            '-af', 'aresample=16000:async=1:first_pts=0', '-ar', str(RATE),
            '-f', 'f32le', str(raw)], check=True)
    if raw.stat().st_size < 4 * HOP:
        raise SystemExit('Fewer than 10 ms of audio.')
    return np.memmap(raw, dtype='<f4', mode='r')


def levels(x, n):
    out = np.empty(n, dtype=np.float32)
    for i in range(0, n, 6000):
        j = min(i + 6000, n)
        blocks = x[i*HOP:j*HOP].reshape(-1, HOP)
        out[i:j] = 10 * np.log10(np.maximum(np.mean(blocks**2, axis=1), 1e-12))
    med = np.lib.stride_tricks.sliding_window_view(np.pad(out, 2, mode='symmetric'), 5)
    return np.median(med, axis=1)


def pitch(x, db, lo, hi, gate):
    try:
        import parselmouth as pm
    except ImportError:
        raise SystemExit('Install praat-parselmouth for --pitch, or omit --pitch.')
    hz = np.zeros(len(db), dtype=float)
    for a in range(0, len(db), 4500):
        b = min(a + 4500, len(db))
        i, j = max(a-100, 0), min(b+100, len(db))
        if (j-i) / FPS < 4/lo:
            continue
        snd = pm.Sound(x[i*HOP:j*HOP].astype(float), RATE)
        target = (np.arange(a-i, b-i)+.5)/FPS
        estimates = []
        for floor, ceiling in [(lo, hi), (lo*.9, hi*1.1), (lo*1.1, hi*.9)]:
            p = snd.to_pitch_ac(time_step=.01, pitch_floor=floor, pitch_ceiling=ceiling,
                                silence_threshold=.045, voicing_threshold=.45)
            times = p.xs()
            idx = np.clip(np.round((target-times[0])/.01).astype(int), 0, len(times)-1)
            f = p.selected_array['frequency'][idx]
            ok = (abs(times[idx]-target)<.009) & (p.selected_array['strength'][idx]>.55)
            estimates.append(np.where(ok, f, 0))
        v, wide, tight = estimates
        good = (db[a:b]>gate) & (v>0) & (abs(wide-v)<6) & (abs(tight-v)<6)
        hz[a:b] = np.where(good, v, 0)
    return hz


def intervals(values, threshold, seconds):
    edges = np.flatnonzero(np.diff(np.r_[False, values < threshold, False]))
    return [(int(a), int(b)) for a, b in edges.reshape(-1, 2) if b-a >= round(seconds*FPS)]


def summarize(x, db, hz, start, end, gate, minimum):
    i, j = round(start*FPS), min(len(db), round(end*FPS))
    if not 0 <= i < j <= len(db) or end > len(db)/FPS + .05 or start < 0:
        raise SystemExit(f'Window {start:g}–{end:g} outside decoded sound ({len(db)/FPS:.2f} s).')
    vals = db[i:j]
    quiet = intervals(vals, gate, minimum)
    voiced = hz[i:j][hz[i:j] > 0]
    power = np.mean(x[i*HOP:j*HOP]**2, dtype=np.float64)
    sensitivity = []
    for g in [gate-5, gate, gate+5]:
        for m in sorted(set([max(.01, round(minimum-.05, 2)), minimum, round(minimum+.05, 2)])):
            runs = intervals(vals, g, m)
            sensitivity.append([g, m, sum(b-a for a,b in runs)/FPS])
    return dict(range=[i/FPS, j/FPS], quietSeconds=sum(b-a for a,b in quiet)/FPS,
                quietRuns=[[(i+a)/FPS, (i+b)/FPS] for a,b in quiet],
                sensitivity=sensitivity, stableSeconds=len(voiced)/FPS,
                medianHz=round(float(np.median(voiced)), 1) if len(voiced)>=5 else None,
                rmsDbfs=round(10*math.log10(power), 2) if power else None)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('media', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--span', type=float, nargs=2, action='append', metavar=('FROM', 'TO'))
    p.add_argument('--threshold', type=float, default=-34)
    p.add_argument('--min-quiet', type=float, default=.25)
    p.add_argument('--pitch', action='store_true')
    p.add_argument('--band', type=float, nargs=2, default=[70, 450], metavar=('LOW', 'HIGH'))
    a = p.parse_args()
    if not (a.media.is_file() and a.output.suffix.lower()=='.json' and a.output.resolve()!=a.media.resolve()):
        p.error('Choose an existing media file and a different .json output.')
    if not (25 <= a.band[0] < a.band[1]/1.3 <= 1300 and -105 <= a.threshold <= -5
            and .01 <= a.min_quiet < 3600):
        p.error('Check the pitch range, threshold and minimum quiet duration.')
    if not all(shutil.which(x) for x in ('ffmpeg','ffprobe')):
        p.error('Install FFmpeg with ffprobe on PATH.')
    path = a.media.resolve()
    offset, duration = probe(path)
    with tempfile.TemporaryDirectory() as tmp:
        samples = decode(path, Path(tmp)/'mono.f32')
        try:
            n = len(samples)//HOP
            if duration > 0:
                n = min(n, round(duration*FPS))
            db = levels(samples, n)
            hz = pitch(samples, db, *a.band, a.threshold) if a.pitch else np.zeros(n)
            spans = a.span or [(0, n/FPS)]
            reports = [summarize(samples, db, hz, s, e, a.threshold, a.min_quiet)
                       for s,e in spans]
            grid = np.column_stack((np.clip(np.rint(-db), 0, 120), np.rint(hz))).astype('<u2')
            result = dict(version=1, duration=duration or n/FPS, audioOffset=round(offset, 5),
                          soundEnd=n/FPS, step=.01, band=a.band if a.pitch else None,
                          threshold=a.threshold, minimum=a.min_quiet, windows=reports,
                          grid=base64.b64encode(grid.tobytes()).decode('ascii'))
            a.output.write_text(json.dumps(result, allow_nan=False, separators=(',',':')), encoding='utf-8')
            for w in reports:
                print({k:v for k,v in w.items() if k not in ('quietRuns','sensitivity')})
            print('Quiet means low recording level. Verify each speech boundary by ear.')
        finally:
            del samples


if __name__ == '__main__':
    main()
