"""Measure prepared frames and derive modest secondary corrections for the silver-jubilee cut."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image

root = Path(__file__).resolve().parents[1]
media = root / 'public/film-media'
analysis = root / 'analysis'
plan = json.loads((analysis/'silver-jubilee-timeline.json').read_text(encoding='utf-8'))
jobs = {}
for s in plan['scenes']:
    label = s['media_label']
    if s['trim']:
        key = f"S{s['scene_number']:02}"
        jobs[key] = ('video', media/f'video/{key}-{label}.mp4', s)
    else:
        jobs[label] = ('photo', media/f'photo/{label}.jpg', None)
    if s.get('picture_tail'):
        key = s['picture_tail']['media_label']
        jobs[key] = ('photo', media/f'photo/{key}.jpg', None)

def correction(item):
    key, (kind, path, scene) = item
    if kind == 'video':
        frames = []
        for fraction in (.22, .52, .80):
            clip_frames = scene.get('picture_tail', {}).get('from_frame', scene['duration_frames'])
            t = (scene['picture_trim_before'] + fraction*clip_frames) / plan['fps']
            data = subprocess.check_output(
                ['ffmpeg','-v','error','-threads','1','-ss',str(t),'-i',str(path),
                 '-frames:v','1','-vf','scale=192:108','-pix_fmt','rgb24','-f','rawvideo','-threads','1','pipe:1'])
            frames.append(np.frombuffer(data,dtype=np.uint8).reshape(-1,3))
        pix = np.concatenate(frames).astype(float)/255.
    else:
        with Image.open(path) as im:
            im.thumbnail((300,225))
            pix = np.asarray(im.convert('RGB')).reshape(-1,3).astype(float)/255.
    lum = pix @ np.array([.2126,.7152,.0722])
    percentiles = np.percentile(lum,[7,50,93,99])
    neutral = pix[(np.ptp(pix,axis=1)<.13)&(lum>.20)&(lum<.83)]
    neutral_delta = np.median(neutral-neutral.mean(axis=1,keepdims=True),axis=0) if len(neutral)>150 else np.zeros(3)
    strength = .22 if key in ('S01','S07','S10','S11','S22','P035') else .44
    channel_gain = 1-np.clip(neutral_delta*strength,-.024,.024)
    dark,mid,bright,white = percentiles
    lift = float(np.clip((.47-mid)*.10, -.016, .035))
    contrast = float(np.clip(1.012+(.53-(bright-dark))*.045, .988, 1.032))
    shoulder = float(np.clip((white-.92)*.45,0,.04))
    return key, {
        'luma_percentiles': [round(float(x),4) for x in percentiles],
        'neutral_rgb_delta': [round(float(x),4) for x in neutral_delta],
        'exposure': round(1+lift,4),
        'contrast': round(contrast,4),
        'rgb': [round(float(x),4) for x in channel_gain],
        'highlight_rolloff': round(shoulder,4),
    }

with ThreadPoolExecutor(max_workers=4) as pool:
    table=dict(pool.map(correction,jobs.items()))
(analysis/'silver-jubilee-color.json').write_text(json.dumps(table,indent=2)+'\n',encoding='utf-8')
print(f'Measured {len(table)} picture assets')
