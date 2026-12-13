#!/usr/bin/env python3
"""Check an authored study and build an offline English HTML player."""
import argparse
import base64
import json
import math
from pathlib import Path
from urllib.parse import quote

ASSETS = Path(__file__).resolve().parent.parent/'assets'


def check(condition, message):
    if not condition:
        raise ValueError(message)


def number(n):
    return type(n) in (int, float) and math.isfinite(n)


def strings(d, required, optional=()):
    check(isinstance(d, dict), 'Expected an object.')
    for key in list(required)+[key for key in optional if key in d]:
        check(isinstance(d.get(key), str) and d[key].strip(), f'Missing or empty text for {key}.')


def span(v, lo, hi, label):
    check(isinstance(v, list) and len(v)==2 and all(number(n) for n in v)
          and lo <= v[0] < v[1] <= hi, f'Invalid {label} within {lo}–{hi}.')


def load_study(path):
    d = json.loads(path.read_text(encoding='utf-8'))
    strings(d, ['title','question','reading','coverage','method'])
    length = d.get('duration')
    check(number(length) and length>0, 'duration must be positive seconds.')
    scenes = d.get('scenes')
    check(isinstance(scenes, list) and scenes, 'Supply at least one scene.')
    check(type(d.get('focus',1)) is int and 1 <= d.get('focus',1) <= len(scenes),
          'focus must be a one-based scene number.')
    for i, s in enumerate(scenes):
        strings(s, ['title','act','observation','interpretation','limit','practice'], ['quote','translation'])
        check(number(s.get('start')) and 0 <= s['start'] < length and
              (s['start']>scenes[i-1]['start'] if i else s['start']==0),
              f'Scene {i+1} must follow the previous scene. Start at zero.')
    for i, s in enumerate(scenes):
        start = s['start']
        end = scenes[i+1]['start'] if i+1<len(scenes) else length
        span(s.get('clip'), start, end, f'clip for scene {i+1}')
        check(isinstance(s.get('cues'),list) and s['cues'], f'Add timed cues for scene {i+1}.')
        last = -1
        for c in s['cues']:
            check(isinstance(c,list) and len(c)==2 and number(c[0]) and start<=c[0]<end and
                  c[0]>last and isinstance(c[1],str) and c[1].strip(), f'Invalid cue in scene {i+1}.')
            last = c[0]
        if 'test' in s:
            test = s['test']
            strings(test,['question','reveal'])
            takes = test.get('takes')
            check(isinstance(takes,list) and 2 <= len(takes) <= 6, 'Provide two to six takes.')
            for t in takes:
                strings(t,['label'])
                span(t.get('range'),0,length,'test range')
                if 'omit' in t:
                    span(t['omit'], *t['range'], 'omission')
                    check(t['range'][0] < t['omit'][0] and t['omit'][1] < t['range'][1],
                          'Leave media on both sides of the omission.')
    return d


def prepare(d, media, metrics, out):
    payload = {'study': d, 'media': '', 'metrics': None}
    if media:
        check(media.is_file(), 'Media file missing.')
        try:
            local = media.resolve().relative_to(out.resolve().parent)
            payload['media'] = quote(local.as_posix())
        except ValueError:
            print('Source outside page folder. Use Choose recording in the player.')
    if metrics:
        m = json.loads(metrics.read_text(encoding='utf-8'))
        check(m['version']==1 and m['step']==.01 and number(m['duration']) and
              abs(m['duration']-d['duration'])<.5, 'Metrics and study clock disagree.')
        grid = base64.b64decode(m['grid'], validate=True)
        check(len(grid)%4==0 and 0<len(grid)/400<=d['duration']+.5, 'Unexpected metrics size.')
        payload['metrics'] = {k:m[k] for k in ('grid','band','threshold','minimum')}
    return json.dumps(payload,allow_nan=False,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('notes',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--media',type=Path)
    p.add_argument('--metrics',type=Path)
    a = p.parse_args()
    try:
        check(a.output.suffix.lower()=='.html' and all(a.output.resolve()!=x.resolve()
              for x in [a.notes, a.media, a.metrics, ASSETS/'reader.html'] if x), 'Choose a new .html path.')
        data = load_study(a.notes)
        page = (ASSETS/'reader.html').read_text(encoding='utf-8')
        check(page.count('@@PAYLOAD@@')==1, 'Invalid template.')
        page = page.replace('@@PAYLOAD@@', prepare(data,a.media,a.metrics,a.output))
        a.output.write_text(page, encoding='utf-8')
        print(f'Built {a.output.name} with {len(data["scenes"])} scenes.')
    except (ValueError, KeyError, OSError, TypeError) as e:
        p.error(str(e))


if __name__ == '__main__':
    main()
