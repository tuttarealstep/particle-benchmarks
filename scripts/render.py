"""Silent, deterministic, illustrative replay of measured median update rates."""
import json, pathlib, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT=pathlib.Path(__file__).resolve().parent.parent
D=json.loads((ROOT/'results/summary.json').read_text())
W,H,FPS=1080,1350,30
STAGES=[(1000,3),(10000,3),(50000,4),(250000,4),(1000000,7)]
ROWS=[('blood','Blood','0.0.26','#ff4b62'),('rust','Rust','1.101.0','#ff9c5b'),
      ('bun','Bun · JS','1.5.0','#f4e3bf'),('node','Node · JS','24.24.0','#7dd598'),
      ('python','Python','3.12.16','#66b0ff')]
FONTROOT='/usr/share/fonts/truetype'
def font(size,bold=False,mono=False):
    p=f'{FONTROOT}/dejavu/DejaVuSansMono'+('-Bold' if bold else '')+'.ttf' if mono else f'{FONTROOT}/artifacts/inter/Inter_'+('700Bold' if bold else '400Regular')+'.ttf'
    if not pathlib.Path(p).exists(): # Inter not installed: fall back to DejaVu Sans
        p=f'{FONTROOT}/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf'
    return ImageFont.truetype(p,size)
F={k:font(s,b,m) for k,s,b,m in [('hero',67,True,False),('title',25,True,False),('small',18,False,False),('label',36,True,False),('metric',42,True,True),('meta',18,False,True),('foot',20,False,False),('cap',17,True,True)]}
def update(p):
    p[:,3]+=.125
    p[:,0]+=p[:,2];p[:,1]+=p[:,3]
    for axis,bound in [(0,1024),(1,768)]:
        lo=p[:,axis]<0;hi=p[:,axis]>bound
        p[lo,axis]*=-1;p[lo,axis+2]*=-1
        p[hi,axis]=2*bound-p[hi,axis];p[hi,axis+2]*=-1
def initialize(n):
    k=min(n,{1000:95,10000:180,50000:320,250000:600,1000000:950}[n])
    idx=np.random.default_rng(42).choice(n,k,replace=False)
    return np.stack([(idx*17)%1024,(idx*31)%768,(idx%29-14)*.25,(idx%23-11)*.25],axis=1).astype(float)
def rgb(h):return tuple(bytes.fromhex(h[1:]))
def scale(c,s):return tuple(int(x*s) for x in c)
def format_ms(t):
    if t<.01:return f'{t*1000:.2f} µs'
    if t<.1:return f'{t:.3f} ms'
    if t<100:return f'{t:.2f} ms'
    return f'{t:.1f} ms'
def stage_frames(n,duration,stage_idx):
    group=D[str(n)];fastest=max(k['steps_per_sec'] for k in group.values())
    rate={k:60*v['steps_per_sec']/fastest for k,v in group.items()}
    sample={key:initialize(n) for key,*_ in ROWS};ticks={k:0 for k in sample}
    for frame in range(duration*FPS):
        t=frame/FPS
        im=Image.new('RGB',(W,H),'#0a0c11');d=ImageDraw.Draw(im)
        d.text((40,26),'THE PARTICLE TEST',font=F['title'],fill='#f0f3f8')
        d.text((1040,30),'CPU  /  01',font=F['cap'],fill='#8691a3',anchor='ra')
        d.text((38,68),f'{n:,}',font=F['hero'],fill='#f6f7fa')
        d.text((1025,103),'PARTICLES',font=F['title'],fill='#bfc7d4',anchor='ra')
        d.text((40,152),'Same physics. Measured update time per step.',font=F['small'],fill='#9eaabd')
        for s,(count,_) in enumerate(STAGES):
            x=40+s*202
            d.rounded_rectangle((x,186,x+188,191),radius=2,fill=('#ff4b62' if s==stage_idx else '#303745'))
        for i,(key,label,ver,accent) in enumerate(ROWS):
            y=211+i*197
            d.rounded_rectangle((36,y,1044,y+183),radius=16,fill='#151a23',outline='#293241',width=1)
            d.rounded_rectangle((36,y+12,42,y+171),radius=3,fill=accent)
            d.text((59,y+13),label,font=F['label'],fill=accent)
            d.text((60,y+57),f'v{ver}',font=F['meta'],fill='#8793a7')
            d.text((58,y+87),format_ms(group[key]['ms']),font=F['metric'],fill='#f2f5fa')
            fps=group[key]['steps_per_sec']
            d.text((60,y+140),f'{fps:,.0f} steps/s',font=F['meta'],fill='#b1bbcb')
            box=(391,y+11,1029,y+169)
            d.rounded_rectangle(box,radius=11,fill='#0b1018',outline='#303849',width=1)
            # reference grid and inset visual sample, same positions/physics in each row.
            for gx in [519,647,775,903]:
                d.line((gx,y+17,gx,y+163),fill='#171f2b',width=1)
            for gy in [y+52,y+90,y+129]:
                d.line((398,gy,1023,gy),fill='#171f2b',width=1)
            target=int(t*rate[key])
            while ticks[key]<target:
                update(sample[key]);ticks[key]+=1
            color=rgb(accent)
            for j,(xx,yy,_,__) in enumerate(sample[key]):
                px=400+xx/1024*620
                py=y+20+yy/768*140
                rad=2.2 if n<=10000 else 1.6 if n<=250000 else 1.3
                if j%7==0:
                    d.ellipse((px-rad*2,py-rad*2,px+rad*2,py+rad*2),fill=scale(color,.25))
                d.ellipse((px-rad,py-rad,px+rad,py+rad),fill=scale(color,.55+.45*((j%13)/12)))
            # proportional time accumulation indicator; labels do not imply screen FPS.
            d.rounded_rectangle((400,y+158,1020,y+163),radius=2,fill='#252e3d')
            progress=max(2,int(620*min(1,(ticks[key]+t*rate[key]%1)/(60*duration))))
            d.rounded_rectangle((400,y+158,400+progress,y+163),radius=2,fill=accent)
        d.text((40,1210),'Compute only · median of 10 batches · single CPU core',font=F['foot'],fill='#e1e6ee')
        d.text((40,1241),'Sampled animation; replay speed normalized at each load.',font=F['foot'],fill='#8793a7')
        d.text((40,1271),'AMD EPYC 9V74 cloud VM  /  Blood pre-alpha',font=F['small'],fill='#8793a7')
        d.text((1040,1304),'@tuttarealstep',font=F['title'],fill='#f0f3f8',anchor='ra')
        if frame==duration*FPS//2 and n==1000000:im.save(ROOT/'preview.png')
        yield im
if __name__=='__main__':
    proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(ROOT/'particle-test.mp4')],stdin=subprocess.PIPE)
    for idx,(n,sec) in enumerate(STAGES):
        for im in stage_frames(n,sec,idx):
            proc.stdin.write(im.tobytes())
    proc.stdin.close()
    assert proc.wait()==0
