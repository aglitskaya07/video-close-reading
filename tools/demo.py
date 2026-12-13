#!/usr/bin/env python3
"""Make a self-contained, silent 12-second lesson for each player language."""
import argparse
import base64
import json
from pathlib import Path
import subprocess as sp
import tempfile

from PIL import Image, ImageDraw, ImageFont
from package import ROOT, content

W, H, FPS = 960, 540, 30


def smooth(t, a, b):
    x = max(0, min(1, (t-a)/(b-a)))
    return x*x*(3-2*x)


def scene(t, lang, font):
    paper = '#f1ede4'
    ink = '#182539'
    blue = '#1952bf'
    red = '#b13332'
    img = Image.new("RGB", (W,H), paper)
    p = ImageDraw.Draw(img)
    p.rounded_rectangle((35,30,925,510),20,fill='#fffcf6',outline='#e1dccd',width=2)
    question = 'Which line is longer?' if lang == 'en' else 'Какая линия длиннее?'
    p.text((480,111),question,fill=ink,font=font,anchor='mm')
    for y, stop, color in [(243,727,blue),(347,665,red)]:
        p.line((298,y,stop,y), fill=color,width=12)
        p.ellipse((stop-7,y-7,stop+7,y+7),fill=color)
    if t<4.6:
        # A flat cursor hand. Its palm hides the two starts until the exit.
        dx = round(-470*smooth(t,4,4.6))
        dy = round(26*(1-smooth(t,1.58,2)))
        def rect(x0,y0,x1,y1,radius,color):
            p.rounded_rectangle((dx+x0,dy+y0,dx+x1,dy+y1),radius,fill=color)
        for margin, color in [(4,ink),(0,'#ffd484')]:
            e = margin
            rect(0-e,267-e,285+e,365+e,8,color)
            rect(183-e,211-e,345+e,394+e,46,color)
            rect(242-e,221-e,422+e,265+e,22,color)
            rect(287-e,264-e,371+e,308+e,22,color)
            rect(277-e,305-e,361+e,350+e,22,color)
            rect(250-e,349-e,339+e,394+e,22,color)
        for y,stop in [(265,350),(307,341),(349,325)]:
            p.line((dx+305,dy+y,dx+stop,dy+y),fill=ink,width=3)
        rect(98,247,153,385,6,ink)
        rect(104,253,147,379,4,'#50678b')
        p.ellipse((dx+117,dy+348,dx+133,dy+364),fill='#fdf1dd')
    if t>=7:
        y = round(555-384*smooth(t,7,9))
        x = round(206+92*smooth(t,7.85,9))
        p.rounded_rectangle((x-47,y,x,y+252),5,fill='#f2c65e',outline=ink,width=2)
        for i in range(24):
            yy = y+12+i*10
            p.line((x-(22 if i%5==1 else 12),yy,x,yy),fill=ink,width=2)
        if t>=9:
            ext = 52*smooth(t,9,10)
            p.line((298,295-ext,298,295+ext),fill=ink,width=3)
            for yy in (243,347):
                p.ellipse((292, yy-6,304,yy+6),fill=ink)
    return img


def make(lang, font, out):
    with tempfile.TemporaryDirectory() as temp:
        movie = Path(temp)/'lesson.mp4'
        cmd = ['ffmpeg','-v','error','-f','rawvideo','-s',f'{W}x{H}','-framerate',str(FPS),
               '-pix_fmt','rgb24','-i','pipe:0','-an','-vcodec','libx264','-preset','veryfast',
               '-g','15','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)]
        with sp.Popen(cmd,stdin=sp.PIPE) as proc:
            for i in range(12*FPS):
                proc.stdin.write(scene(i/FPS,lang,font).tobytes())
        if proc.returncode:
            raise RuntimeError('Could not render the demo.')
        media = 'data:video/mp4;base64,'+base64.b64encode(movie.read_bytes()).decode('ascii')
    study = json.loads(content('assets/example.json',lang))
    study['coverage'] = (
        'An original 12-second silent animation. The notes follow the entire clip. Try both versions at scene 2.'
        if lang=='en' else 'Учебная анимация без звука длится 12 секунд. Размечен весь ролик. Во второй сцене можно сравнить две версии.'
    )
    study['method'] = (
        'The source runs at 30 frames per second. Take B skips 4.9–6.7 seconds in the player. This is a timing demonstration. No viewer responses have been collected.'
        if lang=='en' else 'В записи 30 кадров в секунду. В варианте Б плеер пропускает отрезок 4,9–6,7 с. Это демонстрация изменения длины паузы. Отклики зрителей не собирались.'
    )
    page = content('assets/reader.html',lang).decode('utf-8')
    data = json.dumps(dict(study=study,media=media,metrics=None),ensure_ascii=False).replace('<',r'\u003c')
    page = page.replace("media-src 'self' file: blob:", "media-src 'self' file: blob: data:")
    page = page.replace('@@PAYLOAD@@',data).replace('id="ears"', 'id="ears" hidden').replace('id="eyes"', 'id="eyes" hidden')
    out.mkdir(exist_ok=True,parents=True)
    (out/f'demo-{lang}.html').write_text(page,encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--font',required=True,help='Path to a font with Latin and Cyrillic letters')
    parser.add_argument('--out',type=Path,default=ROOT/'downloads')
    args=parser.parse_args()
    for lang in ['en','ru']:
        make(lang,ImageFont.truetype(args.font,48),args.out)
