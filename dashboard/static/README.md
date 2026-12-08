# Static media

Files here are served at `/app/static/<name>` (`server.enableStaticServing`).

## Dashboard hero video

The Dashboard hero plays these automatically; delete them and the hero falls
back to its built-in green gradient and contour lines.

| File | What |
|---|---|
| `hero.mp4` | Silent, seamless 8.5 s loop. H.264 MP4, 1920×800, ~2.9 MB. |
| `hero-poster.jpg` | The loop's first frame, shown while the video loads and, in place of the video, to visitors whose device asks for reduced motion. |

The current footage is an AI-generated (Gemini) aerial glide over rice paddies.
It plays behind a dark-green gradient that stays dark under the text column
(about the first 540px), so the busy part of any replacement belongs on the right.

### Replacing the footage

Start from a 16:9 clip (8–12 s, no text or people), then make the loop and poster
with ffmpeg. The crop keeps a 1920×800 band and drops the bottom strip, where
generators put their logo; the 1.5 s fade into the opening frames hides the jump
back to the start (it shortens the clip by 1.5 s; 10 s in -> 8.5 s out):

```powershell
$fc = "[0:v]crop=1920:800:0:40,split=2[a][b];[a]trim=start_frame=36,setpts=PTS-STARTPTS[main];[b]trim=end_frame=36,setpts=PTS-STARTPTS[head];[main][head]xfade=transition=fade:duration=1.5:offset=7,format=yuv420p[out]"
ffmpeg -i source.mp4 -filter_complex $fc -map "[out]" -an -c:v libx264 -preset veryslow -crf 27 -movflags +faststart hero.mp4
ffmpeg -i hero.mp4 -frames:v 1 -q:v 4 hero-poster.jpg
```

For a 24 fps, 10 s source: `start_frame`/`end_frame` = 36 (1.5 s) and
`offset` = length − 1.5 − 1.5 = 7. Adjust both if the source differs.
