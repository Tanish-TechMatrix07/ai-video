"""Generate the original instrumental timing bed for the anniversary preview."""
from pathlib import Path
import json
import wave
import numpy as np
from scipy.signal import lfilter
import subprocess
import sys

root=Path(__file__).resolve().parents[1]
silver='--silver' in sys.argv
timeline='silver-jubilee-timeline.json' if silver else 'master-timeline.json'
plan=json.loads((root/'analysis'/timeline).read_text(encoding='utf-8'))
rate=32000
rng=np.random.default_rng(8625)
count=round(plan['duration_seconds']*rate)
track=np.zeros((count,2),dtype=np.float32)
def osc(freq,t):
    return np.sin(2*np.pi*freq*t)
def note(n):
    return 440*2**((n-69)/12)
def add(at,samples,pan,gain):
    start=round(at*rate)
    duration=min(len(samples),count-start)
    if duration<=0:
        return
    track[start:start+duration,0]+=samples[:duration]*gain*np.sqrt((1-pan)*.5)
    track[start:start+duration,1]+=samples[:duration]*gain*np.sqrt((1+pan)*.5)
def pluck(n,at,gain,pan,duration=3.1):
    t=np.arange(round(duration*rate))/rate
    f=note(n)
    tone=osc(f,t)+.35*osc(f*2.004,t)*np.exp(-1.9*t)+.15*osc(f*3.012,t)*np.exp(-4*t)+.04*osc(f*5.025,t)*np.exp(-15*t)
    add(at,tone*(1-np.exp(-t*85))*np.exp(-2.1*t)*np.clip((duration-t)*8,0,1),pan,gain)
def pad(n,at,duration,gain,pan):
    t=np.arange(round(duration*rate))/rate
    f=note(n)
    slow=2*np.pi*f*t+.11*osc(4.7,t)
    tone=.58*np.sin(slow)+.24*osc(f*1.003,t+.017)+.12*osc(f*2.004,t)+.045*osc(f*3.001,t)
    env=np.sin(np.pi/2*np.clip(t/1.35,0,1))**2*np.sin(np.pi/2*np.clip((duration-t)/2.25,0,1))**2
    add(at,tone*env,pan,gain)
def drum(at,bass,gain,pan):
    t=np.arange(int(.46*rate))/rate
    f=73 if bass else 188
    env=(1-np.exp(-t*430))*np.exp(-t*(11 if bass else 20))
    skin=np.sin(2*np.pi*(f*t+.40*(1-np.exp(-t*42))))+.30*osc(f*(1.60 if bass else 1.47),t)
    tone=(skin+.21*lfilter([1,-.83],[1],rng.standard_normal(t.size))*np.exp(-t*22))*env
    add(at,tone,pan,gain)

chords=[(50,57,62,66),(47,54,59,62),(43,55,59,62),(45,52,57,64)]
phrases=[(2,3,2,1),(1,2,3,2),(0,2,3,2),(1,3,2,1)]
for ch_idx,ch in enumerate(plan['chapters']):
    start,end=(ch[k]/25 for k in ('start_frame','end_frame_exclusive'))
    lively=ch_idx in (5,6)
    beat=.60 if ch_idx==5 else .71 if ch_idx==6 else .91 if ch_idx in (1,2,3) else 1.03
    bar=beat*4
    nbar=max(1,int(np.ceil((end-start)/bar)))
    for j in range(nbar):
        now=start+j*bar
        chord=chords[(ch_idx+j)%4] if ch_idx!=8 else chords[0]
        length=min(bar+2.0,end-now+.65)
        if length<=.4:
            continue
        for k,key in enumerate(chord):
            pad(key,now,length,(.039 if k else .041)*(1.15 if lively else .86),(-.51,-.22,.20,.51)[k])
        for k,index in enumerate(phrases[j%4]):
            if ch_idx in (0,8) and k in (1,3):
                continue
            at=now+k*beat
            if at>=end-.25:
                continue
            velocity=(1,.60,.78,.56)[k]*(.068 if lively else .055)
            pluck(chord[index]+(12 if k==2 else 0),at,velocity,(-.36,.21,.33,-.16)[k])
            if lively:
                drum(at,k%2==0,.074 if k%2==0 else .041,-.15 if k%2==0 else .20)
                if k in (1,3) and at+beat/2<end:
                    drum(at+beat/2,False,.023,.38)
# The short accents land on existing picture edits in the dance and cake run.
for sc in plan['scenes']:
    n=sc['scene_number']
    at=sc['start_frame']/25
    if n in (32,33,34,35,36,37,38,40,42,44):
        drum(at,n in (32,34,36,38,42),.105 if n in (32,38) else .066,.05)
    if n in (2,13,42,53,56):
        pluck(74 if n not in (53,56) else 69,at+.12,.042,.30)
# Cross-feed a short stereo room and keep a clean master headroom.
for delay,gain in ((.091,.15),(.147,.11),(.211,.075),(.311,.038)):
    k=int(delay*rate)
    track[k:,1]+=gain*track[:-k,0].copy()
    track[k:,0]+=gain*.82*track[:-k,1].copy()
time=np.arange(count)/rate
fade=np.minimum(np.clip(time/1.2,0,1),np.clip((plan['duration_seconds']-time)/2.8,0,1))
track*=fade[:,None]
track*=.53/np.max(np.abs(track))
dest=root/'public/film-media/audio'
dest.mkdir(parents=True,exist_ok=True)
stem='silver-jubilee-score' if silver else 'preview-score'
tmp=dest/f'{stem}.wav'
with wave.open(str(tmp),'wb') as handle:
    handle.setnchannels(2)
    handle.setsampwidth(2)
    handle.setframerate(rate)
    handle.writeframes(np.rint(track*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(tmp),'-c:a','aac','-b:a','192k','-ar','48000',str(dest/f'{stem}.m4a')],check=True)
tmp.unlink()
