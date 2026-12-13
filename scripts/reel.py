#!/usr/bin/env python3
"""Render selected, unaltered source passages with timed, authored notes."""
import argparse
import json
import shutil
import subprocess as sp
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from study import load_study, check


def run(args, work):
    sp.run(['ffmpeg','-hide_banner','-v','error','-nostdin','-y',*args],cwd=work,check=True)


def clock(t):
    k = round(100*t)
    return f'{k//6000:02}:{k//100%60:02}.{k%100:02}'


def lines(draw, message, font_path, w, h):
    for size in range(36, 16, -1):
        font = ImageFont.truetype(font_path, size)
        result = ['']
        for word in message.split():
            new = (result[-1]+' '+word).strip()
            if draw.textlength(new,font=font) <= w:
                result[-1] = new
            else:
                result.append(word)
        if all(draw.textlength(line,font=font)<=w for line in result) and (size+6)*len(result)<=h:
            return result, font
    raise ValueError(f'Shorten this caption or split it into more cues: {message[:65]}')


def caption(path, font, n, s, t, note):
    image = Image.new('RGB',(1280,168),'#f9f8f4')
    draw = ImageDraw.Draw(image)
    draw.rectangle((0,0,9,167),fill='#a2144d')
    heading = f'{n:02}   /   {clock(t)}     {s["act"]}   /   {s["title"]}'
    rows, f = lines(draw, heading, font, 1200, 32)
    draw.text((38,8),rows[0],fill='#a2144d',font=f)
    rows, f = lines(draw, note, font, 1200, 116)
    for i, line in enumerate(rows):
        draw.text((38,44+i*(f.size+6)),line,fill='#201f1e',font=f)
    image.save(path)


def render(media, font, n, s, k, sound, work):
    a,b = s['clip']
    notes = [(t,note) for t,note in s['cues'] if a < t < b]
    first = next((v for t,v in reversed(s['cues']) if t<=a),s['title'])
    notes.insert(0,(a,first))
    entries = []
    for i,(t,note) in enumerate(notes):
        name = f'caption{i}.png'
        caption(work/name,font,n,s,t,note)
        end = notes[i+1][0] if i+1<len(notes) else b
        entries.extend([f"file '{name}'",f'duration {end-t:.6f}'])
    entries.append(f"file '{name}'")
    (work/'notes.txt').write_text('\n'.join(entries)+'\n',encoding='utf-8')
    args = ['-ss',str(a),'-t',str(b-a),'-i',media,'-f','concat','-safe','1','-i','notes.txt']
    graph = ('[0:v:0]fps=30,scale=1280:552:force_original_aspect_ratio=decrease:force_divisible_by=2,'
             'pad=1280:552:(ow-iw)/2:(oh-ih)/2,setsar=1,tpad=stop_mode=clone:stop_duration=0.1[v];'
             '[1:v]fps=30,setsar=1[c];[v][c]vstack=inputs=2[out]')
    if sound:
        graph += ';[0:a:0]aresample=48000:async=1:first_pts=0,apad[a]'
    args.extend(['-filter_complex',graph,'-map','[out]'])
    if sound:
        args.extend(['-map','[a]','-ac','2','-c:a','aac','-b:a','160k'])
    name = f'clip{k}.mp4'
    run(args+['-map_metadata','-1','-map_chapters','-1','-c:v','libx264','-preset','veryfast',
              '-pix_fmt','yuv420p','-crf','19','-t',str(b-a),name],work)
    return f"file '{name}'"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('notes',type=Path)
    p.add_argument('media',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--font',type=Path,required=True,help='Local .ttf or .otf covering the caption language')
    p.add_argument('--scenes',type=int,nargs='+',help='One-based numbers, in order')
    a = p.parse_args()
    try:
        check(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'Install FFmpeg and ffprobe.')
        check(a.output.suffix.lower()=='.mp4' and not a.output.exists(), 'Choose a new .mp4 output.')
        d = load_study(a.notes)
        media = str(a.media.resolve(strict=True))
        meta = json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_entries',
                      'stream=codec_type:format=duration',media]))
        types = [s['codec_type'] for s in meta['streams']]
        check('video' in types, 'A video stream is required.')
        check(abs(float(meta['format']['duration'])-d['duration'])<.5,'Recording duration mismatch.')
        ids = a.scenes or list(range(1,len(d['scenes'])+1))
        check(all(1<=n<=len(d['scenes']) for n in ids),'Invalid scene number.')
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)
            parts = [render(media,str(a.font.resolve(strict=True)),n,d['scenes'][n-1],k,
                            'audio' in types,work) for k,n in enumerate(ids)]
            (work/'clips.txt').write_text('\n'.join(parts)+'\n',encoding='utf-8')
            run(['-f','concat','-safe','1','-i','clips.txt','-c','copy','-movflags','+faststart',
                 str(a.output.resolve())],work)
        print(f'Rendered {len(ids)} annotated excerpts. Verify cuts and audio before sharing.')
    except (ValueError,TypeError,KeyError,OSError,sp.CalledProcessError) as e:
        p.error(str(e))


if __name__ == '__main__':
    main()
