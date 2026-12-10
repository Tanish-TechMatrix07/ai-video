"""Build the silver-jubilee edit without changing the approved source manifest."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
analysis = root / 'analysis'
plan = json.loads((analysis / 'master-timeline.json').read_text(encoding='utf-8'))
fps = plan['fps']
# Shorten playback inside the existing prepared clips. Each entry is (head removed, frames kept).
trims = {
    1: (0, 82), 2: (0, 144), 3: (0, 144), 4: (4, 108), 5: (0, 88),
    7: (0, 64), 8: (8, 178), 10: (0, 107), 17: (0, 138), 20: (0, 84),
    25: (0, 79), 27: (9, 174), 28: (10, 125), 29: (4, 119),
}

def stamp(n):
    return f'{n//(fps*3600):02}:{n//(fps*60)%60:02}:{n//fps%60:02}:{n%fps:02}'

position = 0
for shot in plan['scenes']:
    number = shot['scene_number']
    head, keep = trims.get(number, (0, shot['duration_frames']))
    assert 0 <= head and 0 < keep and head + keep <= shot['duration_frames']
    assert not shot.get('picture_tail') or (head == 0 and keep == shot['duration_frames'])
    shot.update(
        reference_start_frame=shot['start_frame'],
        reference_duration_frames=shot['duration_frames'],
        picture_trim_before=head,
        start_frame=position,
        end_frame_exclusive=position + keep,
        duration_frames=keep,
        start_timecode=stamp(position),
        end_timecode_exclusive=stamp(position + keep),
        duration_seconds=keep/fps,
    )
    position += keep

for chapter in plan['chapters']:
    members = [s for s in plan['scenes'] if s['chapter_id'] == chapter['id']]
    chapter.update(start_frame=members[0]['start_frame'],end_frame_exclusive=members[-1]['end_frame_exclusive'],
                   start_timecode=members[0]['start_timecode'],end_timecode_exclusive=members[-1]['end_timecode_exclusive'])
plan.update(title='25 Years Together', duration_frames=position, duration_seconds=position/fps,
            duration_timecode=stamp(position))
(analysis / 'silver-jubilee-timeline.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(f'{position} frames · {stamp(position)}')
