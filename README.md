# A Celebration of Togetherness

A 25th anniversary film built with Remotion. The editable composition is `AnniversaryFilm` at 1920 × 1080, 25 fps and 6,706 frames. The repository includes the original photos and footage, prepared edit assets, review materials, and exported previews.

## Set up the project

Install Git, Git LFS, and Node.js 24 LTS. Run these commands in PowerShell:

```powershell
git lfs install
git clone https://github.com/Tanish-TechMatrix07/ai-video.git
cd ai-video
git lfs pull
npm.cmd ci
```

The media download is several gigabytes. If Studio shows missing images or footage after cloning, run `git lfs pull` in the repository and refresh Studio. Git LFS downloads the original assets and prepared files needed by the composition.

## Open Remotion Studio

```powershell
npm.cmd run dev
```

Open the local URL printed in your terminal and select **AnniversaryFilm**. The default URL is [http://localhost:3000/AnniversaryFilm](http://localhost:3000/AnniversaryFilm).

## Export the current edit

```powershell
npm.cmd run preview
```

This creates `output/anniversary-preview.mp4` at 960 × 540 with H.264 video and stereo AAC. Each run replaces that preview file. To write to a new file, give Remotion a different output path:

```powershell
npx.cmd remotion render AnniversaryFilm output/anniversary-preview-next.mp4 --scale=0.5 --concurrency=2 --codec=h264 --audio-codec=aac
```

The latest checked-in caption edit is [anniversary-preview-updated.mp4](output/anniversary-preview-updated.mp4). Open it locally after the Git LFS download.

## Project files

| Path | Contents |
| --- | --- |
| `src/` | Remotion composition, captions, photo framing, transitions, and sound mix |
| `photo/` | Original photos and camera footage |
| `public/selected-photos/` | Curated photos and backups |
| `public/film-media/` | Prepared video, photo, and audio assets used in Studio |
| `analysis/` | Storyboard, inventories, contact sheets, and audio review |
| `output/` | Exported previews |

Open [audio-review.html](analysis/audio-review.html) from the local checkout to audition the numbered camera excerpts. The preview uses a temporary original score and provisional camera ambience. Dialogue candidates are muted pending listening approval.

Run `npm.cmd run lint` to check ESLint and TypeScript. The setup above uses the prepared assets. Regenerating those assets requires FFmpeg and FFprobe on your PATH, Python, and the Pillow, NumPy, and SciPy packages.

```powershell
python -m pip install Pillow numpy scipy
python scripts/prepare-film.py --replace
python scripts/preview-score.py
python scripts/scene-music.py
python scripts/audio-review.py
```
