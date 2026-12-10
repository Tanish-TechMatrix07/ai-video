"""Verify the exported film and compare matched frames with the preceding preview."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import file_digest
import json
from pathlib import Path
import re
import subprocess

from PIL import Image, ImageDraw, ImageFont

root=Path(__file__).resolve().parents[1]
analysis=root/'analysis'
base=root/'output/anniversary-preview.mp4'
new=root/'output/anniversary-preview-v2.mp4'
def read(name):
    return json.loads((analysis/name).read_text(encoding='utf-8'))
def run(args):
    return subprocess.run([str(x) for x in args],capture_output=True,timeout=180,check=True)
def probe(p):
    return json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p]).stdout)
def hash_matches(item):
    with (root/item['source']).open('rb') as f:
        return file_digest(f,'sha256').hexdigest()==item['sha256']
v1=read('master-timeline.json')
v2=read('silver-jubilee-timeline.json')
p=probe(new)
video=next(s for s in p['streams'] if s['codec_type']=='video')
audio=next(s for s in p['streams'] if s['codec_type']=='audio')
assert (video['width'],video['height'],video['avg_frame_rate'],video['codec_name'])==(960,540,'25/1','h264')
assert (audio['channels'],audio['sample_rate'],audio['codec_name'])==(2,'48000','aac')
assert int(video['nb_frames'])==v2['duration_frames']
assert abs(float(p['format']['duration'])-v2['duration_seconds'])<.05
assert len(v1['scenes'])==len(v2['scenes'])==56
assert all(a['source']==b['source'] and a['trim']==b['trim'] for a,b in zip(v1['scenes'],v2['scenes'],strict=True))
assert all(s['start_frame']==(v2['scenes'][i-1]['end_frame_exclusive'] if i else 0)
           for i,s in enumerate(v2['scenes']))
ps=read('photo-inventory.json')['photos']
vs=read('video-inventory.json')['videos']
assert len(ps)==179 and len(vs)==48
with ThreadPoolExecutor(max_workers=4) as pool:
    assert all(pool.map(hash_matches,ps+vs))
print('Verified all 227 original SHA-256 checksums.',flush=True)
black=run(['ffmpeg','-nostdin','-hide_banner','-i',new,'-vf','blackframe=amount=97:threshold=18',
           '-an','-f','null','NUL']).stderr.decode(errors='replace')
dark=[int(n) for n in re.findall(r'\bframe:(\d+)\s+pblack:',black)]
unexpected=[n for n in dark if 16<=n<v2['duration_frames']-28]
if unexpected:
    raise ValueError(f'Unexpected dark frames: {unexpected}')
stats=run(['ffmpeg','-nostdin','-hide_banner','-i',new,'-vn','-af','ebur128=peak=true','-f','null','NUL']).stderr.decode(errors='replace').rsplit('Summary:',1)[-1]
lufs=float(re.search(r'\bI:\s*(-?[\d.]+) LUFS',stats)[1])
peak=float(re.search(r'\bPeak:\s*(-?[\d.]+) dBFS',stats)[1])
assert -16<=lufs<=-14 and peak<=-1

samples=[(1,.57),(2,.52),(3,.53),(4,.50),(6,.48),(8,.51),(9,.55),(13,.55),(16,.51),
         (19,.48),(21,.58),(25,.56),(26,.50),(27,.45),(29,.57),(31,.48),(32,.51),(34,.62),
         (38,.49),(40,.48),(41,.55),(42,.46),(44,.53),(47,.51),(50,.59),
         (51,.51),(52,.44),(54,.58),(56,.33),(56,.74)]
def when(plan,scene,fraction):
    s=plan['scenes'][scene-1]
    return s['start_frame']+round(s['duration_frames']*fraction)
def capture(path,plan,w,h):
    pts=[when(plan,*sample) for sample in samples]
    expr='+'.join(f'eq(n\\,{n})' for n in pts)
    raw=run(['ffmpeg','-v','error','-nostdin','-i',path,'-an','-vf',f'select={expr},scale={w}:{h}',
             '-fps_mode','vfr','-f','rawvideo','-pix_fmt','rgb24','-threads','1','pipe:1']).stdout
    step=w*h*3
    assert len(raw)==step*len(pts),len(raw)
    return [(n,Image.frombytes('RGB',(w,h),raw[i*step:(i+1)*step]))
             for i,n in enumerate(pts)]
def font(name,size):
    return ImageFont.truetype('C:/Windows/Fonts/'+name,size)
def tc(n):
    return f'{n//1500:02}:{n//25%60:02}:{n%25:02}'
paper='#f5f0e6'
ink='#232c30'
with ThreadPoolExecutor(max_workers=2) as pool:
    prev=pool.submit(capture,base,v1,296,166)
    updated=pool.submit(capture,new,v2,296,166)
    before,after=prev.result(),updated.result()
def grid(images,plan,title,filename):
    cell_w,cell_h=314,195
    im=Image.new('RGB',(5*cell_w,63+6*cell_h),paper)
    d=ImageDraw.Draw(im)
    d.text((10,12),title,font=font('baskvill.ttf',30),fill=ink)
    for i,((scene,_),(frame,thumb)) in enumerate(zip(samples,images,strict=True)):
        x=10+i%5*cell_w
        y=60+i//5*cell_h
        im.paste(thumb,(x,y))
        shot=plan['scenes'][scene-1]
        d.text((x,y+170),f"{tc(frame)}  {shot['title'][:30]}",font=font('segoeui.ttf',13),fill=ink)
    im.save(analysis/filename,quality=92,subsampling=0)
grid(before,v1,'Existing preview  /  Rendered frames','anniversary-preview-original-contact-sheet.jpg')
grid(after,v2,'Silver jubilee  /  Rendered frames','anniversary-preview-v2-contact-sheet.jpg')
pairs=[1,2,3,7,11,12,14,16,18,19,20,21,22,25,26,28,29]
comparison=Image.new('RGB',(1248,77+((len(pairs)+1)//2)*202),paper)
d=ImageDraw.Draw(comparison)
d.text((12,12),'25 Years Together  /  Before & After',font=font('baskvill.ttf',31),fill=ink)
for index in range(4):
    d.text((12+index*310,51),'Existing preview' if index%2==0 else 'Silver jubilee V2',
           font=font('segoeuib.ttf',14),fill=ink)
for i,j in enumerate(pairs):
    for k,frameset in enumerate((before,after)):
        frame,thumb=frameset[j]
        x=12+(i%2)*620+k*310
        y=74+(i//2)*202
        comparison.paste(thumb,(x,y))
        d.text((x,y+171),f"{tc(frame)}  {v2['scenes'][samples[j][0]-1]['title'][:30]}",
               font=font('segoeui.ttf',13),fill=ink)
comparison.save(analysis/'anniversary-preview-v2-comparison.jpg',quality=91,subsampling=0)
(analysis/'silver-jubilee-audit.json').write_text(json.dumps({
    'runtime_seconds':v2['duration_seconds'],'frames':int(video['nb_frames']),'fps':25,
    'resolution':[960,540],'codec':video['codec_name'],'audio_codec':audio['codec_name'],'audio_channels':audio['channels'],'sample_rate':48000,
    'integrated_lufs':lufs,'true_peak_dbtp':peak,'expected_black_fade_frames':dark,
    'unexpected_black_frames':unexpected,'original_photo_checksums_matched':len(ps),'original_video_checksums_matched':len(vs),
    'before_and_after_samples':len(samples),'comparison_pairs':len(pairs)
},indent=2)+'\n',encoding='utf-8')
print(f'Picture and technical audit passed. {lufs} LUFS / {peak} dBTP. {len(samples)} matched samples per version.')
