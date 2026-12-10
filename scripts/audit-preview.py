"""Validate prepared assets, then audit and sample the complete preview."""
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from hashlib import file_digest
from pathlib import Path
import json,re,subprocess,sys
from PIL import Image,ImageDraw,ImageFont

root=Path(__file__).resolve().parents[1]
analysis=root/'analysis'
media=root/'public/film-media'
def data(name):
    return json.loads((analysis/name).read_text(encoding='utf-8'))
def run(args):
    p=subprocess.run([str(x) for x in args],capture_output=True,timeout=180)
    if p.returncode:
        raise RuntimeError(p.stderr.decode(errors='replace'))
    return p
def probe(file):
    return json.loads(run(['ffprobe','-v','error','-show_format','-show_streams','-of','json',file]).stdout)
def digest(row):
    with (root/row['source']).open('rb') as f:
        return file_digest(f,'sha256').hexdigest()==row['sha256']
plan=data('master-timeline.json')
clips=data('selected-video-clips.json')['selected_segments']
raw_videos=data('video-inventory.json')['videos']
raw_photos=data('photo-inventory.json')['photos']
assert len(raw_videos)==48 and len(raw_photos)==179
scenes=plan['scenes']
assert len(scenes)==56 and len(clips)==34
pos=0
for s in scenes:
    assert s['start_frame']==pos
    assert s['end_frame_exclusive']==pos+s['duration_frames']
    pos=s['end_frame_exclusive']
assert pos==6706 and plan['fps']==25
assert {'P068','P035','P128','P176','P069'} <= {s['media_label'] for s in scenes}
cues=json.loads((root/'src/film/audio-cues.json').read_text(encoding='utf-8'))
assert len(cues)==31 and all((media/c['path']).is_file() for c in cues)
assert (media/'audio/preview-score.m4a').is_file()
def asset(s):
    tail=s.get('picture_tail')
    if tail:
        assert 0<tail['from_frame']<s['duration_frames']
        with Image.open(media/f"photo/{tail['media_label']}.jpg") as still:
            still.verify()
    if not s['trim']:
        with Image.open(media/f"photo/{s['media_label']}.jpg") as still:
            still.verify()
        return
    f=media/f"video/S{s['scene_number']:02}-{s['media_label']}.mp4"
    x=probe(f)['streams'][0]
    clip_frames=tail['from_frame'] if tail else s['duration_frames']
    assert x['codec_name']=='h264' and int(x['nb_frames'])==clip_frames,f
    assert Fraction(x['avg_frame_rate'])==25 and (x['width'],x['height'])==(1920,1080),f
    assert (Fraction(str(s['trim']['end_seconds_exclusive']))-Fraction(str(s['trim']['start_seconds'])))*25==clip_frames,f
with ThreadPoolExecutor(max_workers=4) as pool:
    list(pool.map(asset,scenes))
if '--preflight' in sys.argv:
    print('Verified all 56 prepared picture assets, 31 audio cues, five anchors, trim lengths and contiguous timeline.')
    raise SystemExit
with ThreadPoolExecutor(max_workers=4) as pool:
    assert all(pool.map(digest,raw_videos+raw_photos))

f=root/'output/anniversary-preview.mp4'
p=probe(f)
v=next(s for s in p['streams'] if s['codec_type']=='video')
a=next(s for s in p['streams'] if s['codec_type']=='audio')
assert (v['codec_name'],v['width'],v['height'],Fraction(v['avg_frame_rate']),int(v['nb_frames']))==('h264',960,540,25,6706)
assert a['codec_name']=='aac' and abs(float(a['duration'])-268.24)<.07
black=run(['ffmpeg','-hide_banner','-nostdin','-i',f,'-vf','blackframe=amount=97:threshold=18',
           '-an','-f','null','NUL']).stderr.decode(errors='replace')
black_frames=list(map(int,re.findall(r'\bframe:(\d+)\s+pblack:',black)))
unexpected=[n for n in black_frames if n>=20 and n<6681]
sound=run(['ffmpeg','-hide_banner','-nostdin','-i',f,'-vn','-af','ebur128=peak=true','-f','null','NUL']).stderr.decode(errors='replace').rsplit('Summary:',1)[-1]
(sound_i,)=re.findall(r'\bI:\s*(-?[\d.]+) LUFS',sound)
(sound_peak,)=re.findall(r'\bPeak:\s*(-?[\d.]+) dBFS',sound)
assert float(sound_peak)<-1
chosen=[1,2,3,4,5,6,8,9,11,13,14,15,17,18,20,21,23,25,26,27,29,30,31,32,33,34,35,38,41,42,44,46,47,50,51,53,54,55,56]
frames={s['start_frame']+round(s['duration_frames']*.57):s for s in scenes if s['scene_number'] in chosen}
# Extra final frame while the second closing line is fully visible.
frames[scenes[-1]['start_frame']+134]=scenes[-1]
width,height=306,172
selector='+'.join(f'eq(n\\,{n})' for n in frames)
raw=run(['ffmpeg','-nostdin','-v','error','-i',f,'-an','-vf',f'select={selector},scale={width}:{height}',
         '-fps_mode','vfr','-pix_fmt','rgb24','-threads','1','-f','rawvideo','pipe:1']).stdout
stride=width*height*3
assert len(raw)==len(frames)*stride
cols=5
cell_w,cell_h=326,210
sheet=Image.new('RGB',(cols*cell_w,56+cell_h*((len(frames)+cols-1)//cols)), '#1a1411')
d=ImageDraw.Draw(sheet)
def font(name,size):
    return ImageFont.truetype(f'C:/Windows/Fonts/{name}',size)
d.text((12,10),'A Celebration of Togetherness   /   Rendered preview',font=font('georgia.ttf',29),fill='#f7e8d3')
for j,(n,s) in enumerate(sorted(frames.items())):
    thumb=Image.frombytes('RGB',(width,height),raw[j*stride:(j+1)*stride])
    x,y=j%cols*cell_w+10,j//cols*cell_h+53
    sheet.paste(thumb,(x,y))
    tc=f'{n//1500:02}:{n//25%60:02}:{n%25:02}'
    d.text((x,y+176),f"{tc}  {s['media_label']}  {s['title'][:29]}",font=font('segoeui.ttf',14),fill='#f7e8d3')
sheet.save(analysis/'rendered-contact-sheet.jpg',quality=90,subsampling=0)
(analysis/'quality-audit.md').write_text(f"""# Anniversary preview quality audit

| Check | Observed result |
| --- | --- |
| Composition | AnniversaryFilm, 1920 × 1080 at 25 fps, 6,706 frames |
| Preview file | H.264 / AAC, 960 × 540, {v['nb_frames']} frames at 25 fps, {float(p['format']['duration']):.2f} s |
| Picture sources | All 56 paths passed prepared-media checks. The 34 video assets match the planned frame counts and 25 fps frame grid. |
| Timeline | 56 contiguous scenes. All five anchor photographs present. Cake coverage is still photography. |
| Source integrity | All 179 original photo and 48 original video checksums match the prior inventories. |
| Black-frame scan | {len(black_frames)} frames met FFmpeg's black threshold. {len(unexpected)} fell outside the opening and closing fade ranges. |
| Audio signal | {sound_i} LUFS integrated, {sound_peak} dBTP. Sampled as AAC after export. |
| Listening review | 31 extracted camera cues ready to audition. The preview contains provisional ambience and an original temporary score. Dialogue remains unapproved. |
| Render inspection | {len(frames)} frames sampled from the completed preview. See the contact sheet. |

[Rendered contact sheet](rendered-contact-sheet.jpg) · [Preview MP4](../output/anniversary-preview.mp4) · [Audio review](audio-review.html)
""",encoding='utf-8')
print(f"Verified full preview, original media integrity, {len(frames)} rendered samples, {len(unexpected)} unexpected black frames, {sound_i} LUFS, {sound_peak} dBTP.")
if unexpected:
    print('Unexpected dark frames:',unexpected)
