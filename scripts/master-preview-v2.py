"""Master an already rendered V2 preview while keeping its encoded picture intact."""
import json
from pathlib import Path
import re
import subprocess
import sys

root=Path(__file__).resolve().parents[1]
source=Path(sys.argv[1]).resolve()
output=Path(sys.argv[2]).resolve()
if output.exists():
    raise FileExistsError(output)
plan=json.loads((root/'analysis/silver-jubilee-timeline.json').read_text(encoding='utf-8'))
samples=plan['duration_frames']*48000//plan['fps']
settings='I=-15.2:TP=-1.6:LRA=9'
prefix=['ffmpeg','-nostdin','-hide_banner','-i',str(source)]
first=subprocess.run([*prefix,'-vn','-af','loudnorm='+settings+':print_format=json','-f','null','NUL'],
                    capture_output=True,text=True,check=True)
measured=json.loads(re.findall(r'\{\s*"input_i"\s*:[\s\S]*?\}',first.stderr)[-1])
params=(
    'loudnorm='+settings+f":measured_I={measured['input_i']}:measured_LRA={measured['input_lra']}"
    f":measured_TP={measured['input_tp']}:measured_thresh={measured['input_thresh']}"
    f":offset={measured['target_offset']}:linear=true:print_format=summary,"
    f"aresample=48000,apad=whole_len={samples},atrim=end_sample={samples}"
)
subprocess.run(
    [*prefix,'-n','-map','0:v:0','-map','0:a:0','-c:v','copy','-af',params,'-c:a','aac',
     '-b:a','256k','-ar','48000','-ac','2','-movflags','+faststart',str(output)],
    check=True,capture_output=True,text=True,
)
stats=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',str(output),'-vn','-af','ebur128=peak=true','-f','null','NUL'],
                     capture_output=True,text=True,check=True).stderr.rsplit('Summary:',1)[-1]
loudness=float(re.search(r'\bI:\s*(-?[\d.]+) LUFS',stats)[1])
peak=float(re.search(r'\bPeak:\s*(-?[\d.]+) dBFS',stats)[1])
print(f'Integrated loudness {loudness} LUFS · true peak {peak} dBTP')
if not (-16.0<=loudness<=-14.0 and peak<=-1.0):
    raise ValueError(f'Master outside target: {loudness} LUFS, {peak} dBTP')
