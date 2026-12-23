# Channel 42 • Night Run

A 16.016-second station ident made on the Apple IIe emulator on vice-1. The sunset, crescent moon, type, mountain skyline, telephone poles, moving road and little number 42 plate all came from Applesoft BASIC.

## On the IIe

NIGHTRUN.BAS is a plain ASCII Applesoft listing. Load it into an empty Applesoft session. Use a fresh session if you have a program you want to keep. Run it with RUN.

| Key | Action |
| --- | --- |
| Space | Draw the next pose |
| A | Return to the first sunset pose |
| B | Return to the first night pose |
| Q | Switch back to text mode and end the program |

The program waits for a single key between finished pictures. Allow it to finish drawing each one. It renders each scene in 32 steps, then wraps around. Lines 100–109 draw the titles and stars, 200–309 draw the sky and mountains, 400–505 draw the highway and power poles, and 600–621 draw the car. Lines 800 and above hold the lettering, stars, ridge and town coordinates.

## How the recording works

The live emulator was izapple2 in 2enh mode running DOS 3.3. The keyboard connection accepted numbered BASIC lines, then RUN. The recorder sent A or B to begin each bank and one space for each subsequent pose. The headless emulator advanced in large batches of cycles between keystrokes. It took tens of millions of cycles to draw each picture. The video speeds up that process.

The frames folder contains the unaltered PNG captures. The two banks run from f00 to f31 and f32 to f63. Each capture is 1128 × 192 samples with non-square pixels. Viewing the PNGs at their raw dimensions will make them look very wide.

The display renderer restores the screen proportions and adds a little CRT softness, scanline shading and glow. Each drawing is held for five fields. The two scenes share the same road motion, so a wipe can change the sky while the drive continues. The road cycles six times over 960 fields.

The 32-beat score was synthesized separately at 48 kHz. Each beat lasts 24,024 samples, exactly 30 NTSC fields. The score isn't audio from the Apple speaker.

## Rebuild from the captures

On Linux, use Bash, a C++17 compiler, FFmpeg with libx264 and ffprobe and Python 3 with NumPy. No emulator or account connection is needed to rerender the saved frames. From the extracted directory, run the following commands.

```bash
python3 verify.py
bash pipeline.sh
python3 qa.py
```

The last command checks the video and audio streams and compares field order against the progressive version. The build makes two videos in exports and uses about 210 MB of working space. Rerunning it replaces those outputs. The included pulse.wav is ready to use. To resynthesize the score, install SciPy and run python3 pulse.py before building.

- Night-Run.mp4 is the progressive viewing copy, 1200 × 900 at 60000/1001 fps with AAC stereo.
- Night-Run-NTSC.mpg is a digital NTSC-format MPEG-2 program stream, 720 × 480 at 30000/1001 fps. Display as 4:3, top field first, 60000/1001 fields per second. The audio is AC-3 stereo. Use deinterlaced playback on a progressive display. A composite television requires a player or converter that provides analog NTSC output.
