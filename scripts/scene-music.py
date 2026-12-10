"""Compose the three original instrumental cues used by the anniversary edit."""
from pathlib import Path
import json
import subprocess
import wave
from io import BytesIO

import numpy as np
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parents[1]
RATE = 32000
PLAN = json.loads((ROOT / 'analysis/master-timeline.json').read_text(encoding='utf-8'))
CUES = json.loads((ROOT / 'src/film/scene-music.json').read_text(encoding='utf-8'))
FPS = PLAN['fps']


class Arrangement:
    def __init__(self, seconds, seed):
        self.seconds = seconds
        self.mix = np.zeros((round(seconds * RATE), 2), dtype=np.float32)
        self.rng = np.random.default_rng(seed)

    def add(self, when, samples, gain, pan=0):
        start = round(when * RATE)
        end = min(start + len(samples), len(self.mix))
        if start >= end:
            return
        stereo = np.sqrt((1 - pan, 1 + pan)) / np.sqrt(2)
        self.mix[start:end] += samples[:end-start, None] * (gain * stereo)

    def play(self, voice, midi, when, duration, gain, pan=0):
        t = np.arange(round(duration * RATE)) / RATE
        hz = 440 * 2 ** ((midi - 69) / 12)
        phi = 2 * np.pi * hz * t
        if voice == 'flute':
            phi += .12*np.sin(2*np.pi*4.7*t) - .21*np.exp(-t*18)
            body = np.sin(phi)+.18*np.sin(phi*2+.55)+.086*np.sin(phi*3)
            breath = sosfilt(butter(2, (900, 5200), btype='bandpass', fs=RATE, output='sos'),
                             self.rng.standard_normal(t.size))
            tone=(body+.045*breath)*fade(t,.085,.13,duration)*(1-.10*t/duration)
        elif voice == 'drone':
            tone = (.71*np.sin(phi)+.29*np.sin(phi*1.001)+.2*np.sin(2.001*phi)+
                    .07*np.sin(3.003*phi))*fade(t,.55,.53,duration)
        elif voice == 'strings':
            drift=.19*np.sin(2*np.pi*5*t)
            tone=(.58*np.sin(phi+drift)+.29*np.sin(phi*1.002-drift)+
                .18*np.sin(phi*2+.8*drift)+.09*np.sin(phi*3))*fade(t,.48,.5,duration)
        elif voice == 'keys':
            tone=(np.sin(phi)+.24*np.sin(2.002*phi)*np.exp(-2.2*t)+
                  .13*np.sin(3.008*phi)*np.exp(-5*t)+
                  .028*np.sin(6.06*phi)*np.exp(-23*t))*np.exp(-1.75*t)*fade(t,.012,.16,duration)
        elif voice == 'bell':
            tone=(np.sin(phi)+.32*np.sin(2.47*phi)*np.exp(-4*t)+
                  .17*np.sin(4.12*phi)*np.exp(-10*t))*np.exp(-2.6*t)*fade(t,.008,.15,duration)
        else:
            tone=(np.sin(phi)+.36*np.sin(phi*2.004)*np.exp(-2*t)+
                .24*np.sin(phi*3.012)*np.exp(-4*t)+.14*np.sin(phi*5.02)*np.exp(-11*t))
            tone*=np.exp(-(4.7 if voice=='pick' else 2.8)*t)*fade(t,.016,.10,duration)
        self.add(when,tone,gain,pan)

    def hit(self, voice, when, gain, pan=0):
        t=np.arange(round(.35 * RATE))/RATE
        noise=self.rng.standard_normal(t.size)
        if voice in ('bass','tabla'):
            freq=60 if voice=='bass' else 172
            phi=2*np.pi*(freq*t+.38*(1-np.exp(-t*31)))
            tone=(np.sin(phi)+.32*np.sin(1.52*phi)+.20*np.sin(2.52*phi))*np.exp(-t*(14 if voice=='bass' else 19))
        else:
            hp=sosfilt(butter(2,1900 if voice=='clap' else 4400,btype='highpass',fs=RATE,output='sos'),noise)
            tail=np.exp(-t*(34 if voice=='clap' else 52))
            if voice=='clap':
                tail += .36*np.where(t>.014,np.exp(-np.maximum(0,t-.014)*54),0)
            tone=hp*tail*.47
        self.add(when,tone*fade(t,.004,.04,.35),gain,pan)

    def encode(self, file, target_peak):
        for seconds, gain in ((.071,.12),(.137,.09),(.229,.06)):
            k=round(seconds*RATE)
            self.mix[k:,0]+=gain*self.mix[:-k,1].copy()
            self.mix[k:,1]+=gain*.87*self.mix[:-k,0].copy()
        self.mix=sosfilt(butter(2,38,btype='highpass',fs=RATE,output='sos'),self.mix,axis=0)
        self.mix*=fade(np.arange(len(self.mix))/RATE,.028,.12,self.seconds)[:,None]
        self.mix*=target_peak/np.max(np.abs(self.mix))
        raw=BytesIO()
        with wave.open(raw,'wb') as w:
            w.setparams((2,2,RATE,0,'NONE','not compressed'))
            w.writeframes(np.rint(self.mix*32767).astype('<i2').tobytes())
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','wav','-i','pipe:0',
                        '-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',str(file)],
                        input=raw.getvalue(),check=True)


def fade(t, attack, release, duration):
    return np.sin(.5*np.pi*np.clip(t/attack,0,1))**2*np.sin(.5*np.pi*np.clip((duration-t)/release,0,1))**2


def temple(a, _):
    beat=.66
    phrases=[
        [62,66,69,71,69,66,64,62],
        [62,64,66,69,74,71,69,66],
        [66,69,71,69,66,64,66,62],
        [64,66,69,74,71,69,66,62],
    ]
    for i in range(4):
        bar=i*8*beat
        for k,n in enumerate((50,57,62)):
            a.play('drone',n,bar,5.8,.035+.008*(k==0),(-.4,0,.4)[k])
        for j,n in enumerate(phrases[i]):
            at=bar+j*beat
            if at>=a.seconds-.20:
                continue
            a.play('pluck',n-12 if j%2==0 else n,at,.82,.048,-.27 if j%2 else .28)
            if j not in (1,6):
                a.play('flute',n,at+.085,.61 if j in (0,4) else .43,.11 if j in (0,4) else .085,.12)
            if i or j>2:
                a.hit('bass' if j in (0,4) else 'tabla',at,.095 if j in (0,4) else .044,-.13 if j%2 else .13)
                if j in (3,6,7):
                    a.hit('tabla',at+beat*.53,.042,.36)
            if j in (0,4):
                a.play('bell',81 if j==0 else 74,at,1.25,.025,.38)


def hall(a, _):
    chords=[(43,55,59,62,69),(47,54,59,62,66),(48,55,59,64,67),(50,57,62,64,69)]
    for i,chord in enumerate(chords):
        at=i*1.95
        for k,n in enumerate(chord):
            a.play('keys',n,at+.052*k,2.75,.108 if k in (0,3) else .082,(-.45,-.28,.10,.34,.49)[k])
            if k in (1,2,4):
                a.play('strings',n,at,2.6,.04,(-.43,0,.43)[(k-1)%3])
        a.play('keys',(74,71,76,74)[i],at+.64,1.55,.079,.2)
        a.play('keys',(71,69,71,67)[i],at+1.22,1.26,.056,-.15)


def dance(a, scene_start):
    beat=.555
    harmony=[(43,55,59,62),(40,52,55,59),(48,55,60,64),(38,54,57,62)]
    motifs=[(74,71,69,67,71,74),(71,67,66,64,67,71),(76,74,72,67,72,76),(74,69,66,69,74,78)]
    for i in range(14):
        bar=i*4*beat
        if bar>=a.seconds:
            break
        chord=harmony[i%len(harmony)]
        melody=motifs[i%len(motifs)]
        for k,n in enumerate(chord[1:]):
            a.play('strings',n,bar,2.45,.034,(-.44,.08,.43)[k])
        for j in range(8):
            at=bar+j*beat/2
            if at>=a.seconds-.16:
                break
            a.hit('shaker',at,.047 if j%2 else .023,(-.39,.44)[j%2])
            if j in (0,4,7):
                a.hit('bass',at,.14 if j==0 else .107,-.11)
                a.play('pick',chord[0] if j!=7 else chord[0]+12,at,.45,.18 if j==0 else .135)
            if j in (2,6):
                a.hit('clap',at,.14,.19)
                a.hit('tabla',at+.027,.052,-.3)
            if j in (0,1,3,4,5,7):
                index=(0,1,1,2,3,4,4,5)[j]
                a.play('pick',melody[index],at,.58,.119 if j in (0,4) else .075,(-.27,.25)[j%2])
                if j in (0,3,4):
                    a.play('keys',melody[index]-12,at+.009,.45,.041,.27)
    for s in PLAN['scenes'][32:37]:
        at=(s['start_frame']-scene_start)/FPS
        a.hit('tabla',at,.11,.09)
        a.play('bell',79,at,1.04,.047,-.35)


for index,(cue,compose,peak) in enumerate(zip(CUES,(temple,hall,dance),(.50,.48,.56),strict=True)):
    first=PLAN['scenes'][cue['firstScene']-1]['start_frame']
    last=PLAN['scenes'][cue['lastScene']-1]['end_frame_exclusive']
    track=Arrangement((last-first)/FPS,20261210+index)
    compose(track,first)
    track.encode(ROOT/'public/film-media'/cue['path'],peak)
    print(cue['name'],first,last,flush=True)
