"""Encode completed Starlit RGB frames. Pure CPU, no hardware codecs.
Python 3.11, numpy, av 18.1. Use --cache as in cpu.py, e.g. python scripts/encode.py --cache D:/frames.
"""
import argparse, os, time, filecmp, sys
from fractions import Fraction
from pathlib import Path
import numpy as np
import av
from av.video.reformatter import Colorspace, VideoReformatter

parser=argparse.ArgumentParser()
parser.add_argument('--cache',required=True,type=Path)
parser.add_argument('--output',type=Path,default=Path(__file__).resolve().parents[1]/'renders')
parser.add_argument('--scene',choices=['card','wall','both'],default='both')
parser.add_argument('--threads',type=int,default=4)
parser.add_argument('--wait',type=int,default=0,help='Seconds to wait for each unfinished frame')
parser.add_argument('--check-only',action='store_true')
args=parser.parse_args()
fps=30
length=240
def log(*s):print(*s,flush=True)

def encode(mode,path,width,height):
    src=args.cache/mode
    def source(i):
        p=src/f'{i:04d}.rgb'
        start=time.monotonic()
        while not p.exists() and time.monotonic()-start<args.wait:time.sleep(.5)
        if not p.exists() or p.stat().st_size!=width*height*3:raise ValueError(f'Missing or incomplete frame {p}')
        return p
    if path.exists():raise FileExistsError(f'Select an empty output directory. {path} already exists.')
    path.parent.mkdir(parents=True,exist_ok=True)
    work=path.with_suffix('.partial.mp4')
    rf=VideoReformatter()
    with av.open(str(work),'w',format='mp4',options={'movflags':'+faststart'}) as out:
        out.metadata['title']='星幕巡游 · '+('立体绘卡' if mode=='card' else '满屏壁纸')
        out.metadata['comment']='Starlit Parade | 152028950 | 2.5D | 8 s loop'
        video=out.add_stream('libx264',rate=fps)
        video.width=width
        video.height=height
        video.pix_fmt='yuv420p'
        video.codec_context.thread_count=args.threads
        video.codec_context.colorspace=video.codec_context.color_primaries=video.codec_context.color_trc=1
        video.codec_context.color_range=1
        video.options={'crf':'14','preset':'medium','g':'60','tune':'animation','x264-params':'aq-mode=3:aq-strength=0.85:deblock=-1,-1'}
        for i in range(1,length+1):
            buf=np.fromfile(source(i),dtype='uint8').reshape((height,width,3))
            raw=av.VideoFrame.from_ndarray(buf,format='rgb24')
            frame=rf.reformat(raw,format='yuv420p',dst_colorspace=Colorspace.ITU709,threads=1)
            frame.pts=i-1
            frame.time_base=Fraction(1,fps)
            for packet in video.encode(frame):out.mux(packet)
            if i%24==0:log(mode,i,'/',length)
        for packet in video.encode(None):out.mux(packet)
    work.replace(path)
    if (src/'0241.rgb').exists() or args.wait:
        first,repeat=source(1),source(241)
        if filecmp.cmp(first,repeat,shallow=False):
            log(mode,'Uncompressed frames 1 and 241 are identical.')
        else:
            delta=np.abs(np.fromfile(first,dtype='uint8').astype('i2')-np.fromfile(repeat,dtype='uint8'))
            log(mode,'1 to 241 (RGB) average difference',delta.mean(),'max',delta.max())
            assert delta.mean()<.1

def inspect(mode,path,w,h):
    # Full decode, timestamp check, first/last continuity and luminance change.
    with av.open(str(path)) as f:
        v=f.streams.video[0]
        v.thread_count=min(args.threads,3)
        assert (v.width,v.height)==(w,h)
        assert v.average_rate==fps and len(f.streams)==1
        assert v.codec_context.name=='h264'
        seq=[]
        for i,frame in enumerate(f.decode(video=0)):
            assert abs(float(frame.time)-i/fps)<.0001 and not frame.is_corrupt
            y=np.frombuffer(frame.planes[0],dtype='uint8').reshape(-1,frame.planes[0].line_size)[:h:6,:w:6].astype('i2')
            if i==0:first=y
            else:seq.append(np.abs(y-prev).mean())
            prev=y
        assert i+1==length
        edge=np.abs(first-prev).mean()
        dur=v.duration*v.time_base
        assert dur==8 and edge<max(seq)*1.5
        log(mode,'verified',v.width,v.height,'fps',v.average_rate,'duration',dur,'frames',i+1,'colorspace',v.codec_context.colorspace)
        log(mode,'mean absolute luma change: min, avg, max, seam',*[round(float(x),3) for x in (min(seq),np.mean(seq),max(seq),edge)],'file',path.stat().st_size)
        assert min(seq)>.01

for mode,name,width,height in [('card','Card',1440,2560),('wall','Wallpaper',1080,1920)]:
    if args.scene not in [mode,'both']:continue
    path=args.output/f'Starlit-Parade-{name}.mp4'
    if not args.check_only:encode(mode,path,width,height)
    inspect(mode,path,width,height)
