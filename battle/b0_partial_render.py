"""B0 partial proof: pipeline stages AFTER stock-footage download, using synthetic
local clips in place of Pexels footage (no PEXELS_API_KEY available).
Runs TTS -> concat audio -> local subtitles -> combine -> subtitle burn-in."""
import os
import subprocess
import sys
import time
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path('/workspace/MoneyPrinter/Backend')))

from moviepy import AudioFileClip, concatenate_audioclips
from tiktokvoice import tts
from utils import TEMP_DIR
from video import combine_videos, generate_subtitles, generate_video

out_dir = Path('/workspace/mp1-b0/partial')
script = Path('/workspace/mp1-b0/script.txt').read_text().strip()
t0 = time.time()

# Synthetic stand-in footage (NOT Pexels): 5 vertical 1080x1920 clips, 12 s each.
clip_paths: list[str] = []
for i, color in enumerate(['0x1f4e79', '0x2e7d32', '0x8e2424', '0x4a148c', '0x37474f']):
    p = out_dir / f'synthetic_{i}.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i',
                    f'color=c={color}:s=1080x1920:d=12:r=30', '-pix_fmt', 'yuv420p', str(p)], check=True)
    clip_paths.append(str(p))

sentences = [s for s in script.split('. ') if s != '']
clips = []
for sentence in sentences:
    p = str(TEMP_DIR / f'{uuid4()}.mp3')
    tts(sentence, 'en_au_002', filename=p)
    clips.append(AudioFileClip(p))
print('sentences:', len(sentences), 'tts_clips:', len(clips))

final_audio = concatenate_audioclips(clips)
tts_path = str(TEMP_DIR / f'{uuid4()}.mp3')
final_audio.write_audiofile(tts_path, logger=None)
audio_dur = final_audio.duration
final_audio.close()

subs = generate_subtitles(audio_path=tts_path, sentences=sentences, audio_clips=clips, voice='en')
print('subtitles:', subs)
combined = combine_videos(clip_paths, audio_dur, 5, 4)
name = generate_video(combined, tts_path, subs, 4, 'center,center', '#FFFF00')
src = TEMP_DIR / name
dst = out_dir / 'partial_render_output.mp4'
dst.write_bytes(src.read_bytes())
for c in clips:
    c.close()
print('audio_duration_s: %.2f' % audio_dur)
print('output:', dst)
print('elapsed_s: %.1f' % (time.time() - t0))
