from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from io import BytesIO
import json,subprocess,sys
from PIL import Image, ImageOps, ImageCms
import numpy as np

root=Path(__file__).resolve().parents[1]
analysis=root/'analysis'
media=root/'public/film-media'
for d in ('video','photo','audio'):
    (media/d).mkdir(parents=True,exist_ok=True)
def read(name):
    return json.loads((analysis/name).read_text(encoding='utf-8'))
plan=read('master-timeline.json')
expected={c['scene_number']:c for c in read('selected-video-clips.json')['selected_segments']}
replace='--replace' in sys.argv
# Contrast, saturation, midtone compensation, red and blue midtone shifts.
grades={
 'V27':(1.03,.94,1.04,-.008,.012),'V03':(1.015,.96,1.01,.005,-.004),
 'V04':(1.0,.94,1.05,-.014,.012),'V05':(1.005,.96,1.06,-.009,.009),
 'V08':(1.025,.96,1.04,-.007,.010),'V09':(1.02,.93,1.03,-.009,.013),
 'V10':(1.018,.96,1.04,-.011,.014),'V11':(1.015,.95,1.04,-.011,.012),
 'V13':(1.02,.94,1.04,-.013,.016),'V14':(1.01,.93,1.06,-.014,.017),
 'V16':(1.025,.96,1.02,-.007,.008),'V17':(1.01,.96,1.075,-.017,.020),
 'V21':(1.02,.96,1.03,-.008,.010),'V22':(1.0,.96,1.09,-.006,.012),
 'V24':(1.018,.96,1.085,-.010,.012),'V23':(1.013,.93,1.03,-.013,.009),
 'V25':(1.02,.96,1.04,-.009,.013),'V26':(1.025,.95,1.04,-.009,.012),
 'V28':(1.015,.96,1.07,-.010,.012),'V29':(1.0,.96,1.11,.004,-.002),
 'V31':(1.017,.94,1.08,.009,-.009),'V32':(1.0,.94,1.09,.009,-.010),
 'V33':(1.015,.96,1.035,.008,-.008),'V34':(1.008,.95,1.07,.008,-.007),
 'V37':(1.005,.94,1.07,.008,-.009),'V38':(1.01,.94,1.06,.008,-.009),
 'V39':(1.005,.94,1.065,.008,-.010),'V43':(1.01,.95,1.05,.005,-.009),
 'V45':(1.012,.96,1.045,.007,-.008),'V46':(1.017,.95,1.05,.008,-.009),
 'V47':(1.015,.95,1.04,.007,-.007),'V48':(1.016,.96,1.022,.004,-.007),
}
def ff(args):
    p=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error',*map(str,args)],capture_output=True,timeout=180)
    if p.returncode:
        raise RuntimeError(p.stderr.decode(errors='replace'))
    return p.stdout
def video_name(s):
    return f"S{s['scene_number']:02}-{s['media_label']}"
def video(s):
    key=s['media_label']
    n=s['scene_number']
    t=s['trim']
    assert expected[n]['trim']==t and expected[n]['source']==s['source']
    name=video_name(s)
    file=media/f'video/{name}.mp4'
    if file.exists() and not replace:
        return
    c,sa,g,r,b=grades[key]
    vf=[]
    if t['source_fps']==100:
        vf.extend([r'select=not(mod(n\,4))','setpts=N/(25*TB)'])
    if key=='V05':
        vf.append('deshake=rx=16:ry=16:edge=mirror:blocksize=8')
    vf.extend([f'eq=contrast={c}:saturation={sa}:gamma={g}:gamma_weight=0.55',
               f'colorbalance=rm={r}:bm={b}:pl=1'])
    if key in {'V04','V31','V32','V34','V43'}:
        vf.append("curves=all='0/0 0.17/0.18 0.72/0.72 0.93/0.92 1/0.99'")
    ff(['-y','-threads','2','-ss',t['start_seconds'],'-i',root/s['source'],'-map','0:v:0','-an',
        '-filter_threads','1','-vf',','.join(vf),'-r','25','-frames:v',
        s.get('picture_tail',{}).get('from_frame',s['duration_frames']),
        '-c:v','libx264','-preset','veryfast','-crf','16','-threads','2','-g','25','-pix_fmt','yuv420p',
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',file])
    print('picture',name,flush=True)
def photo(s):
    dest=media/f"photo/{s['media_label']}.jpg"
    if dest.exists() and not replace:
        return
    with Image.open(root/s['source']) as source:
        source.draft('RGB',(2850,1900))
        still=ImageOps.exif_transpose(source).convert('RGB')
        if source.info.get('icc_profile'):
            try:
                srgb=ImageCms.createProfile('sRGB')
                still=ImageCms.profileToProfile(still,ImageCms.ImageCmsProfile(BytesIO(source.info['icc_profile'])),srgb)
            except (OSError,ImageCms.PyCMSError):
                pass
        still.thumbnail((2500,1780),Image.Resampling.LANCZOS)
        still.save(dest,quality=94,subsampling=0)
def cue_jobs():
    cues=[]
    for n,c in enumerate(plan['source_audio_cues'],1):
        s=plan['scenes'][c['scene_number']-1]
        lead={3:8,6:6,28:8,52:3}.get(s['scene_number'],0)
        start=c['source_start_seconds']-lead/25
        end=c['source_end_seconds_exclusive']
        assert start>=0
        if s['scene_number']==9:
            end+=8/25
        cue_kind=s['audio_plan']['kind']
        use={3:.16,4:.095,5:.075,6:.11,9:.075,11:.07,14:.075,48:.07,49:.065,50:.09,52:.15,54:.09}.get(s['scene_number'],0)
        cues.append({'number':n,'scene':s['scene_number'],'title':s['title'],'kind':cue_kind,
            'mediaLabel':s['media_label'],'source':s['source'],'startSeconds':round(start,2),'endSeconds':round(end,2),
            'timelineFrame':c['start_frame']-lead,'frames':round((end-start)*25),
            'path':f"audio/{n:02}-{s['media_label']}-S{s['scene_number']:02}.m4a",'previewGain':use,
            'note':c['audio_note']})
    return cues
def extract(c):
    dest=media/c['path']
    start=c['startSeconds']
    length=c['endSeconds']-start
    arr=ff(['-ss',start,'-t',f'{length:.4f}','-i',root/c['source'],'-map','0:a:0','-vn',
        '-ar','48000','-ac','2','-af','highpass=f=60','-f','f32le','pipe:1'])
    wave=np.frombuffer(arr,dtype='<f4').reshape(-1,2)
    peak=float(np.max(np.abs(wave)))
    rms=float(np.sqrt(np.mean(wave*wave)))
    safe=min(1,.79/max(peak,1e-6))
    if not dest.exists() or replace:
        ff(['-y','-ss',start,'-t',f'{length:.4f}','-i',root/c['source'],'-map','0:a:0','-vn',
            '-ar','48000','-ac','2','-af',f'highpass=f=60,volume={safe:.6f}',
            '-c:a','aac','-b:a','192k','-movflags','+faststart',dest])
    c.update(sampleRmsDb=round(20*np.log10(max(rms,1e-6)),1),samplePeakDb=round(20*np.log10(max(peak,1e-6)),1),
             reviewAttenuationDb=round(20*np.log10(safe),1))
    return c

if __name__=='__main__':
    picture_jobs=plan['scenes']+[
        {**s['picture_tail'],'media_type':'photo'}
        for s in plan['scenes'] if s.get('picture_tail')
    ]
    with ThreadPoolExecutor(max_workers=3) as pool:
        for _ in pool.map(lambda sc: photo(sc) if sc['media_type']=='photo' else video(sc),picture_jobs):
            pass
    with ThreadPoolExecutor(max_workers=4) as pool:
        cues=list(pool.map(extract,cue_jobs()))
    (root/'src/film/audio-cues.json').write_text(json.dumps(cues,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('Finished all prepared picture and audio assets',flush=True)
