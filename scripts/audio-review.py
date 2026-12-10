"""Build a local audition page for the numbered camera sound excerpts."""
from pathlib import Path
import json

root=Path(__file__).resolve().parents[1]
out=root/'analysis'
cues=json.loads((root/'src/film/audio-cues.json').read_text(encoding='utf-8'))
silver=(out/'silver-jubilee-timeline.json').is_file()
plan=json.loads((out/('silver-jubilee-timeline.json' if silver else 'master-timeline.json')).read_text(encoding='utf-8'))
for cue in cues:
    s=plan['scenes'][cue['scene']-1]
    cue['picture']=s['preview_image']
    cue['timecode']=s['start_timecode']
    head=s.get('picture_trim_before',0)
    relative=cue['timelineFrame']-s.get('reference_start_frame',s['start_frame'])
    trimmed=s['duration_frames']<s.get('reference_duration_frames',s['duration_frames'])
    kept=min(cue['frames']-head,s['duration_frames']-relative) if trimmed else cue['frames']
    cue['listenFrom']=head/plan['fps']
    cue['listenTo']=(head+kept)/plan['fps']
    cue['kind']=cue['kind'].removeprefix('source ').removesuffix(' candidate')
page=r'''<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Anniversary film — Audio review</title>
<style>
:root{color-scheme:dark;--bg:#171310;--card:#221a16;--ivory:#f5eadb;--gold:#e7c58f;--muted:#c0afa0;--line:#503d30}*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ivory);font:15px/1.55 'Segoe UI',sans-serif}
main{max-width:1290px;margin:auto;padding:38px clamp(18px,4vw,64px) 80px}h1,h2{font-family:Georgia,serif;font-weight:normal}h1{font-size:clamp(38px,7vw,73px);line-height:1;margin:6px 0 15px;letter-spacing:-.045em}
h2{font-size:27px;margin:.4em 0}p{margin:.55em 0}.muted{color:var(--muted)}a{color:var(--gold);text-underline-offset:4px}
header{border-bottom:1px solid var(--line);padding-bottom:21px}.shell{display:grid;grid-template-columns:minmax(285px,1fr) minmax(330px,1.15fr);gap:25px;margin-top:24px;align-items:start}
.player{position:sticky;top:16px;background:var(--card);border:1px solid var(--line);padding:16px;min-width:0}
img{width:100%;aspect-ratio:16/9;object-fit:contain;background:#110e0c;display:block}
audio{width:100%;margin:12px 0 4px}
select,button{background:var(--card);color:var(--ivory);border:1px solid var(--line);padding:7px 10px;border-radius:3px;font:inherit}
button{cursor:pointer}button:hover,select:hover,button[aria-current=true]{border-color:var(--gold)}:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
.actions,.filters{display:flex;flex-wrap:wrap;gap:7px;align-items:center}.filters{margin-bottom:10px}.cue{display:grid;grid-template-columns:29px 1fr auto;gap:10px;margin:4px 0;width:100%;text-align:left;background:#1d1714}
.cue .number,.status{font-variant-numeric:tabular-nums;color:var(--gold)}.cue small{display:block;color:var(--muted)}.source{overflow-wrap:anywhere}
@media(max-width:760px){.shell{grid-template-columns:1fr}.player{position:static}}
</style></head>
<body><main>
<header><a href="master-storyboard.md">25 Years Together</a>
<h1>Audio review</h1>
<p>Audition the numbered camera excerpts for speech, blessings, laughter and natural sound.</p>
<p class="muted">FFmpeg measured the audio and local speech recognition probed selected windows. A listener still needs to verify wording, intelligibility and any competing PA music. The preview uses quiet provisional ambience and keeps the dialogue candidates muted.</p>
</header>
<div class="shell">
<section class="player" aria-label="Selected excerpt">
<img id="shot" alt=""><h2 id="title"></h2>
<p class="muted" id="timing"></p>
<audio id="listen" controls preload="metadata"></audio>
<p id="note"></p><p class="muted" id="level"></p>
<p class="source"><a id="original">Open original source</a></p>
<div class="actions"><button id="approve" type="button">Approve cue</button><button id="reject" type="button">Skip cue</button><button id="clear" type="button">Clear decision</button></div>
<p class="status" id="count" aria-live="polite"></p>
<button id="export" type="button">Download Remotion sound settings</button>
</section>
<section aria-label="Cue list">
<div class="filters"><select id="kind" aria-label="Filter by sound type"><option value="">All sounds</option></select><select id="state" aria-label="Filter by decision"><option value="">All decisions</option><option value="pending">Pending</option><option value="approved">Approved</option><option value="skip">Skipped</option></select></div>
<div id="list"></div>
</section>
</div></main>
<script type="application/json" id="cues">__CUES__</script>
<script>
const cues = JSON.parse(document.getElementById('cues').textContent)
const ui = id => document.getElementById(id)
const path = p => '../' + p.split('/').map(encodeURIComponent).join('/')
const label = n => String(n).padStart(2,'0')
const key = 'anniversary-film-audio-review-v1'
let decisions = {}
try { decisions = JSON.parse(localStorage.getItem(key) || '{}') } catch { decisions = {} }
let current = cues[0]
for (const kind of [...new Set(cues.map(c=>c.kind))]) ui('kind').add(new Option(kind,kind))
function render() {
  ui('list').replaceChildren()
  const filtered=cues.filter(c=>(!ui('kind').value||c.kind===ui('kind').value)&&(!ui('state').value||(decisions[c.number]||'pending')===ui('state').value))
  for (const c of filtered) {
    const b=document.createElement('button')
    b.type='button'
    b.className='cue'
    b.setAttribute('aria-current',String(c.number===current.number))
    const no=document.createElement('span')
    no.className='number';no.textContent=label(c.number)
    const desc=document.createElement('span')
    desc.textContent=c.title
    const sub=document.createElement('small')
    sub.textContent=c.mediaLabel+' · '+c.kind
    desc.append(sub)
    const state=document.createElement('small')
    state.textContent=decisions[c.number]||'pending'
    b.append(no,desc,state);b.onclick=()=>open(c)
    ui('list').append(b)
  }
  if (!filtered.length) ui('list').textContent='No cues match these filters.'
  ui('count').textContent='Cue '+label(current.number)+' · '+(decisions[current.number]||'pending')+' · '+Object.values(decisions).filter(d=>d==='approved').length+' approved'
}
function open(c) {
  current=c
  ui('shot').src=path(c.picture);ui('shot').alt=c.title
  ui('title').textContent=label(c.number)+' · '+c.title
  ui('timing').textContent=c.mediaLabel+' · source '+(c.startSeconds+c.listenFrom).toFixed(2)+'–'+(c.startSeconds+c.listenTo).toFixed(2)+' s · picture '+c.timecode
  ui('listen').src=path('public/film-media/'+c.path)+'#t='+c.listenFrom+','+c.listenTo
  ui('note').textContent=c.note
  ui('level').textContent='Source excerpt after high-pass · '+c.sampleRmsDb+' dBFS RMS · peak '+c.samplePeakDb+' dBFS · review trim '+c.reviewAttenuationDb+' dB'
  ui('original').href=path(c.source)
  render()
}
function decide(value) {
  if(value) decisions[current.number]=value;else delete decisions[current.number]
  try {localStorage.setItem(key,JSON.stringify(decisions))} catch {}
  render()
}
ui('approve').onclick=()=>decide('approved')
ui('reject').onclick=()=>decide('skip')
ui('clear').onclick=()=>decide('')
ui('kind').onchange=render
ui('state').onchange=render
ui('export').onclick=()=>{
  const approvedCues=cues.filter(c=>decisions[c.number]==='approved').map(c=>c.number)
  const file=new Blob([JSON.stringify({approvedCues,usePreviewAmbience:false,useSceneMusic:true,scoreFile:'__SCORE__',scoreGain:.86},null,2)],{type:'application/json'})
  const a=document.createElement('a');a.href=URL.createObjectURL(file);a.download='anniversary-sound-props.json';a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
open(current)
</script></body></html>'''
score='audio/silver-jubilee-score.m4a' if silver else 'audio/preview-score.m4a'
(out/'audio-review.html').write_text(page.replace('__SCORE__',score).replace('__CUES__',json.dumps(cues,ensure_ascii=False).replace('<','\\u003c')),encoding='utf-8')
