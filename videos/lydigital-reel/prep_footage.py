"""Cut the phone screen recording to the narration's sentences (speed-matched segments) and
crop the desktop cursor-sparkle insert. Usage: python3 prep_footage.py <project dir>"""
import subprocess, sys
P = sys.argv[1]
# (source start, source end, output duration) — output beats follow the voiceover sentences
PHONE = [(2.0, 4.4, 7.30),    # 0.00 Íme a Bloom … hangulatot teremt (hero)
         (4.4, 6.6, 2.95),    # 7.30 ferde futószalag
         (6.6, 10.8, 3.30),   # 10.25 kezelések íves kártyákon
         (11.0, 17.2, 4.30),  # 13.55 árlista kártyapakli
         (17.2, 20.8, 3.60),  # 17.85 bemutatkozás + vélemények
         (20.8, 26.6, 4.05),  # 21.45 időpontkérő űrlap
         (27.0, 33.6, 3.50)]  # 25.50 menü, ugrás a részekre → 29.00
REPRISE = (1.6, 3.6, 5.0)     # 31.60 hero behind the price card
DESK = (31.7, 34.3)           # 29.00 cursor sparkle over the treatment cards

def phone(segs, out):
    parts, fc = [], []
    for i, (a, b, d) in enumerate(segs):
        fc.append(f"[0:v]trim={a}:{b},setpts=(PTS-STARTPTS)*{d/(b-a):.5f},fps=30,crop=720:1490:0:78,"
                  f"scale=922:1920:flags=lanczos,setsar=1[p{i}]")
        parts.append(f"[p{i}]")
    fc.append("".join(parts) + f"concat=n={len(segs)}:v=1:a=0[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{P}/src/screen.mp4", "-filter_complex", ";".join(fc),
                    "-map", "[v]", "-an", "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-g", "15", out], check=True)

phone(PHONE, f"{P}/public/phone-main.mp4")
phone([REPRISE], f"{P}/public/phone-reprise.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(DESK[0]), "-t", f"{DESK[1]-DESK[0]:.3f}", "-i", f"{P}/src/obs.mp4",
                "-vf", "fps=30,crop=1240:600:340:220,scale=1000:-2:flags=lanczos", "-an", "-c:v", "libx264", "-crf", "14",
                "-pix_fmt", "yuv420p", "-g", "15", f"{P}/public/desk-sparkle.mp4"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{P}/src/bloom.aac", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                "-ar", "48000", "-c:a", "pcm_s16le", f"{P}/public/voice.wav"], check=True)
