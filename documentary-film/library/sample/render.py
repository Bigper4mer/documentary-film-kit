"""Render the original field film, poster and review plates. Run from any directory."""
from functools import lru_cache
import math
from pathlib import Path
import subprocess
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
W, H, FPS, DURATION = 1280, 720, 24, 21
PAPER, INK, SEA, ORANGE = '#f4e9ce', '#102d37', '#30606a', '#b84626'
FONT_ROOT = Path('/System/Library/Fonts/Supplemental')


@lru_cache(None)
def font(kind, size):
    options = {
        'serif': ('Georgia.ttf', 'DejaVuSerif.ttf'),
        'italic': ('Georgia Italic.ttf', 'DejaVuSerif-Italic.ttf'),
        'label': ('Courier New Bold.ttf', 'DejaVuSansMono-Bold.ttf'),
        'sans': ('Arial.ttf', 'DejaVuSans.ttf'),
    }
    mac, fallback = options[kind]
    return ImageFont.truetype(str(FONT_ROOT/mac) if (FONT_ROOT/mac).exists() else fallback, size)


def lettering(d, xy, s, kind='label', size=19, color=INK):
    d.text(xy, s, font=font(kind, size), fill=color, anchor='lt')


def waterline(t):
    # 160 px per metre; the illustrated tide rises from 2.0 to 2.4 m.
    u = min(1, max(0, (t-5)/5))
    return 388 - 64 * u*u*(3-2*u)


def harbor(t, chart=False):
    art = Image.new('RGB', (W,H), PAPER)
    d = ImageDraw.Draw(art)
    # Sun, distant headland and an engraved lighthouse silhouette.
    d.ellipse((881,90,1049,258),fill='#d87245')
    for j in range(16):
        y = 104+j*9
        v = math.sqrt(max(0,84**2-(y-174)**2))
        d.line((965-v,y,965+v,y),fill='#e8a06e',width=2)
    d.polygon([(506,378),(650,330),(714,339),(798,305),(861,320),(938,283),
               (1003,291),(1102,250),(1160,270),(1279,221),(1280,435),(506,435)],fill='#94a89a')
    d.polygon([(647,379),(784,357),(877,337),(992,324),(1074,286),(1134,295),
               (1209,272),(1280,282),(1280,436),(647,436)],fill=SEA)
    d.polygon([(1054,300),(1067,208),(1086,208),(1098,301)],fill=PAPER,outline=INK,width=3)
    d.polygon([(1062,209),(1062,199),(1091,199),(1091,209)],fill=INK)
    d.rectangle((1067,184,1086,198),fill=PAPER,outline=INK,width=3)
    d.polygon([(1062,184),(1077,170),(1092,184)],fill=INK)
    d.line((1077,164,1077,174),fill=INK,width=2)
    d.polygon([(1059,261),(1062,241),(1090,241),(1092,260)],fill=ORANGE)
    # Plotted swells end at a flat local surface near the calibrated staff.
    def surface(x):
        a=min(1,abs(x-890)/180)
        level=waterline(t) if chart else 399
        return level+a*(11*math.sin(x/128+t*.48)+5*math.sin(x/58-t*.32))
    xs=range(0,W+5,5)
    d.polygon([(x,surface(x)) for x in xs]+[(W,H),(0,H)], fill=INK)
    for j in range(31):
        line=[(x,surface(x)+4+j*11+math.sin(x/(56+j*1.6)-t*.36+j*.48)*min(5,j)) for x in xs]
        d.line(line,fill=('#89b1ac' if j%4==0 else '#447580'),width=2 if j%4==0 else 1)
    return art


def staff(d,t):
    x=865
    d.rectangle((x,150,x+68,559),fill=PAPER,outline=INK,width=3)
    for i in range(26):
        y=548-i*16
        major=i%5==0
        d.line((x+3,y,x+(35 if major else 19),y),fill=INK,width=3)
        if i%10==0:
            lettering(d,(x+41,y-8),str(1+i//10),'label',16)
    y=round(waterline(t))
    d.line((x-50,y,x+120,y),fill='#f18a57',width=5)
    d.ellipse((x-7,y-7,x+7,y+7),fill=ORANGE)
    d.rectangle((x+118,y-22,x+237,y+23),fill=INK)
    lettering(d,(x+129,y-12),f'{1+(548-y)/160:.1f} m','label',24,PAPER)


def frame(t, poster=False):
    if t>=17 and not poster:
        im=Image.new('RGB',(W,H),INK); d=ImageDraw.Draw(im)
        d.line((72,116,1208,116),fill='#759aa1',width=2)
        lettering(d,(72,74),'HARBOR NOTEBOOK     /     FILM CREDITS','label',20,'#a9c1b9')
        lettering(d,(72,205),'Ernest Bey','serif',91,PAPER)
        lettering(d,(74,328),'Unparalleled Source','italic',72,'#ebaa76')
        lettering(d,(76,474),'Documentary Film Kit  /  An original illustrated field study','sans',27,PAPER)
        return im
    chart=t>=5 and not poster
    im=harbor(t,chart);d=ImageDraw.Draw(im)
    lettering(d,(55,42),'HARBOR NOTEBOOK',size=21)
    d.line((55,82,1225,82),fill=INK,width=2)
    if chart:
        d.rectangle((40,106,789,303),fill=PAPER)
        lettering(d,(55,115),'READING THE STAFF   /   METRES',size=19,color=ORANGE)
        lettering(d,(51,159),'Follow the waterline.' if t<10 else 'Read across.', 'serif',64)
        lettering(d,(56,255),'Each short mark is one tenth of a metre.' if t<10 else 'Four short marks above two metres.','sans',29)
        staff(d,t)
        if t>=10:
            d.rectangle((55,452,360,572),fill=INK)
            lettering(d,(70,465),'2.4 m','italic',76,PAPER)
    else:
        lettering(d,(52,118),'Reading','serif',106)
        lettering(d,(46,235),'the tide.','italic',115)
        d.rectangle((49,477,689,576),fill=INK)
        lettering(d,(58,493),'A field guide to the tide gauge','sans',35,PAPER)
    d.rectangle((0,646,W,H),fill=PAPER)
    d.line((55,646,1225,646),fill=INK,width=2)
    lettering(d,(55,671),'ERNEST BEY   /   UNPARALLELED SOURCE',size=20)
    lettering(d,(976,671),'FIELD STUDY   01',size=20)
    return im


def score():
    sr=48000
    t=np.arange(sr*DURATION)/sr
    rng=np.random.default_rng(217)
    sea=np.interp(t,np.arange(0,DURATION+.001,.001),rng.normal(0,.022,DURATION*1000+1))
    sea*=.45+.35*np.sin(t*1.42)
    music=np.zeros_like(t)
    for start,pitch in [(0,146.83),(2.5,220),(5,293.66),(7.5,329.63),(10,440),(13.5,293.66),(17,220),(18,146.83)]:
        u=np.maximum(t-start,0)
        env=(t>=start)*(1-np.exp(-u*14))*np.exp(-u*.95)
        music+=env*(.14*np.sin(2*np.pi*pitch*u)+.026*np.sin(2*np.pi*2*pitch*u))
    fade=np.clip(t*2,0,1)*np.clip((DURATION-t)/1.2,0,1)
    stereo=np.stack(((music+sea)*fade,(music+np.roll(sea,91))*fade),axis=1)
    return np.rint(stereo*32767).astype('<i2')


def review_plate(title, note, shots, filename, audio=None):
    im=Image.new('RGB',(1280,510),PAPER);d=ImageDraw.Draw(im)
    lettering(d,(34,30),title,'serif',44)
    lettering(d,(37,98),note,'sans',23)
    for i,(label,image) in enumerate(shots):
        x=36+i*410
        im.paste(image.resize((388,218),Image.Resampling.LANCZOS),(x,159))
        lettering(d,(x,398),label,size=17)
    if audio is not None:
        peaks=np.max(np.abs(audio[:,0].astype(float)).reshape(1008,-1),axis=1)
        for i,p in enumerate(peaks):
            x=36+i*1.2; a=p*20/max(peaks);d.line((x,461-a,x,461+a),fill=SEA)
    im.save(OUT/filename,quality=90)


def storyboard(which):
    im=Image.new('RGB',(640,360),'#f5edda');d=ImageDraw.Draw(im)
    d.rectangle((3,3,636,356),outline='#627679',width=4)
    for i in range(3):
        y=218-which*16+i*13
        d.line([(x,y+7*math.sin(x/43+i)) for x in range(8,635,4)],fill=SEA,width=2)
    if which==0:
        d.ellipse((410,64,477,131),outline=ORANGE,width=4)
        d.polygon([(440,212),(465,147),(524,165),(634,110),(634,214)],outline=INK,width=3)
        lettering(d,(35,55),'Harbor wide','italic',37)
    else:
        d.rectangle((405,39,452,290),outline=INK,width=4)
        for j in range(15): d.line((405,54+j*15,430 if j%5==0 else 418,54+j*15),fill=INK,width=3)
        lettering(d,(32,55),'Follow the rise' if which==1 else 'Hold the reading','italic',33)
        d.line((247,200-which*16,392,200-which*16),fill=ORANGE,width=4)
    return im


def main():
    frame(0,True).save(OUT/'poster.jpg',quality=94)
    audio=score()
    review_plate('Storyboard','Decide what the viewer should see at each cut.',[
        ('01  /  ESTABLISH',storyboard(0)),('02  /  FOLLOW',storyboard(1)),('03  /  READ',storyboard(2))],'storyboard.jpg')
    review_plate('Picture review','Check the surface, tick spacing and final reading against consecutive timed cues.',[
        ('05.00 s  /  2.0 m',frame(5)),('07.50 s  /  2.2 m',frame(7.5)),('10.00 s  /  2.4 m',frame(10))],'picture-review.jpg')
    review_plate('Sound and delivery','The cue resolves on the reading. The last chord decays under the credits.',[
        ('10.00 s  /  READING',frame(10)),('16.00 s  /  HOLD',frame(16)),('17.00 s  /  CREDIT',frame(17))],'mix-review.jpg',audio)
    with tempfile.TemporaryDirectory() as tmp:
        wav=Path(tmp)/'score.wav'
        with wave.open(str(wav),'wb') as w:
            w.setparams((2,2,48000,0,'NONE','not compressed'));w.writeframes(audio.tobytes())
        cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r',str(FPS),'-i','-',
             '-i',str(wav),'-c:v','libx264','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',
             '-metadata','title=Reading the tide','-metadata','artist=Ernest Bey and Unparalleled Source',
             '-movflags','+faststart',str(OUT/'reading-the-tide.mp4')]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
            for i in range(FPS*DURATION): proc.stdin.write(frame(i/FPS).tobytes())
            proc.stdin.close()
            if proc.wait(): raise RuntimeError('Film render failed')


if __name__=='__main__':
    main()
