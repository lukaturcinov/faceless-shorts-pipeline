#!/usr/bin/env python3
"""Example renderer: 'This Oil Lifts 10 Tons'.

Code-generated diagram animation for a vertical Short (1080x1920, 30 fps).
No footage, no photos, no person on screen. Captions are burned in and a
progress bar runs along the bottom. Scene timings are proportional to the
voiceover word counts (34.0 s total).

Usage:
    python examples/render_hydraulics_short.py output.mp4 [--audio voiceover.mp3]

Without --audio the render is silent; with it, the voiceover track is muxed
in with ffmpeg: shorter audio is padded with silence, longer audio is
rejected. Requires ffmpeg and ffprobe on PATH and Pillow (see requirements.txt).

Fonts default to DejaVu Sans or, on macOS and Windows, Arial.
Override with the FONT_BOLD / FONT_REGULAR environment variables.
"""
import argparse
import math
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BG = (13, 20, 32); STEEL = (148, 170, 196); DARK = (32, 45, 66)
OIL = (255, 170, 0); OIL2 = (255, 205, 70); WHITE = (245, 248, 252)
MUTED = (160, 178, 200); RED = (255, 92, 92); GREEN = (80, 220, 160)


def find_font(env, *candidates):
    """Return the font named by env, else the first candidate that exists."""
    if env in os.environ:
        return os.environ[env]
    return next((c for c in candidates if os.path.exists(c)), candidates[0])


FB = find_font("FONT_BOLD",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
               "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
               "C:/Windows/Fonts/arialbd.ttf")
FR = find_font("FONT_REGULAR",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
               "/System/Library/Fonts/Supplemental/Arial.ttf",
               "C:/Windows/Fonts/arial.ttf")


def font(sz, bold=True):
    path = FB if bold else FR
    try:
        return ImageFont.truetype(path, sz)
    except OSError:
        sys.exit(f"cannot load font {path!r}: set FONT_BOLD / FONT_REGULAR")


SCENES = [  # (duration_s, caption)
    (4.2, "This excavator lifts ten tons. No cables or gears lifting this arm. Just oil."),
    (8.0, "Inside this cylinder is a piston. Pump oil in under pressure, and the piston has nowhere to go but out."),
    (8.8, "Pressure times area equals force. At 300 bar on a piston this size, that's over 20 tons of push — from liquid alone."),
    (6.9, "A valve decides which side the oil enters. That one decision extends the arm, or pulls it back."),
    (6.1, "So the strongest part of this machine isn't steel. It's oil. Follow for the next machine."),
]
TOTAL = sum(d for d, _ in SCENES)

def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def caption(draw, text):
    f = font(56)
    lines = wrap(draw, text, f, W - 140)
    lh, bh = 72, len(lines) * 72 + 48
    y0 = H - bh - 90
    draw.rounded_rectangle([40, y0, W - 40, y0 + bh], 28, fill=(0, 0, 0))
    for i, ln in enumerate(lines):
        tw = draw.textlength(ln, font=f)
        draw.text(((W - tw) / 2, y0 + 24 + i * lh), ln, font=f, fill=WHITE)

def header(draw, text, color=OIL):
    f = font(64)
    lines = wrap(draw, text, f, W - 120)
    for i, ln in enumerate(lines):
        tw = draw.textlength(ln, font=f)
        draw.text(((W - tw) / 2, 110 + i * 80), ln, font=f, fill=color)

def excavator(draw, lift):  # lift 0..1
    gy = 1250
    draw.rectangle([0, gy, W, H], fill=(20, 30, 48))
    draw.line([0, gy, W, gy], fill=STEEL, width=4)
    # tracks + body
    draw.rounded_rectangle([150, gy - 130, 560, gy - 30], 50, fill=DARK, outline=STEEL, width=5)
    for x in range(200, 540, 68):
        draw.ellipse([x, gy - 105, x + 44, gy - 61], outline=STEEL, width=4)
    draw.rounded_rectangle([190, gy - 330, 540, gy - 130], 24, fill=(240, 165, 0), outline=WHITE, width=3)
    draw.rectangle([215, gy - 310, 330, gy - 180], fill=(120, 200, 235))  # cab window, empty
    # boom + stick, angle rises with lift
    bx, by = 520, gy - 300
    ang = math.radians(-52 - 14 * lift)
    ex, ey = bx + 380 * math.cos(ang), by + 380 * math.sin(ang)
    draw.line([bx, by, ex, ey], fill=(240, 165, 0), width=64)
    ang2 = math.radians(38 - 30 * lift)
    tx, ty = ex + 250 * math.cos(ang2), ey + 250 * math.sin(ang2)
    draw.line([ex, ey, tx, ty], fill=(240, 165, 0), width=48)
    # hydraulic cylinder along boom (highlighted)
    cx1, cy1 = bx + 40, by + 60
    cx2, cy2 = bx + 300 * math.cos(ang), by + 300 * math.sin(ang) + 46
    draw.line([cx1, cy1, cx2, cy2], fill=OIL, width=26)
    draw.line([cx1, cy1, cx2, cy2], fill=WHITE, width=6)
    # concrete block hanging from tip
    bw, bh = 230, 170
    draw.line([tx, ty, tx, ty + 60], fill=STEEL, width=8)
    draw.rectangle([tx - bw/2, ty + 60, tx + bw/2, ty + 60 + bh], fill=(110, 122, 140), outline=WHITE, width=4)
    f = font(54); t = "10 t"
    draw.text((tx - draw.textlength(t, font=f)/2, ty + 105), t, font=f, fill=WHITE)

def cylinder_scene(draw, p):  # piston extends with p
    x0, y0, x1, y1 = 140, 760, 700, 1010
    draw.rounded_rectangle([x0, y0, x1, y1], 30, outline=STEEL, width=10)
    px = x0 + 180 + 220 * p
    draw.rectangle([x0 + 8, y0 + 8, px, y1 - 8], fill=OIL)          # pressurised oil
    draw.rectangle([px, y0 + 8, px + 70, y1 - 8], fill=WHITE)       # piston
    draw.rectangle([px + 70, (y0+y1)/2 - 34, px + 500, (y0+y1)/2 + 34], fill=STEEL)  # rod
    f = font(50)
    draw.text((x0 + 30, y0 - 90), "OIL IN", font=f, fill=OIL2)
    draw.polygon([(x0+90, y0-20), (x0+150, y0-20), (x0+120, y0+34)], fill=OIL)
    draw.text((px - 40, y1 + 40), "PISTON", font=f, fill=WHITE)
    # pressure arrows
    for i in range(4):
        ax = x0 + 70 + i * 95
        if ax < px - 60:
            draw.line([ax, (y0+y1)/2, ax + 56, (y0+y1)/2], fill=(90, 50, 0), width=12)
            draw.polygon([(ax+56, (y0+y1)/2-18), (ax+56, (y0+y1)/2+18), (ax+88, (y0+y1)/2)], fill=(90,50,0))

def formula_scene(draw, p):
    f1, f2 = font(120), font(76)
    t = "P × A = F"
    draw.text(((W - draw.textlength(t, font=f1))/2, 520), t, font=f1, fill=WHITE)
    bar = int(300 * min(1, p * 1.4)); tons = 24 * min(1, p * 1.4)
    for i, (label, val, col) in enumerate([
            ("PRESSURE", f"{bar} bar", OIL2), ("PISTON Ø", "100 mm", STEEL),
            ("PUSH", f"{tons:.0f} tons", GREEN)]):
        y = 760 + i * 190
        draw.rounded_rectangle([120, y, W-120, y+150], 24, fill=DARK)
        draw.text((170, y+42), label, font=font(52), fill=MUTED)
        draw.text((W-170-draw.textlength(val, font=f2), y+30), val, font=f2, fill=col)

def valve_scene(draw, p):
    # spool valve: block slides, flow arrows switch sides halfway
    x0, y0, x1, y1 = 190, 720, 890, 920
    draw.rounded_rectangle([x0, y0, x1, y1], 24, outline=STEEL, width=8)
    shift = 130 * (1 if p > 0.5 else -1) * min(1, abs(p-0.5)*6)
    cx = (x0+x1)/2 + shift
    draw.rectangle([cx-110, y0+16, cx+110, y1-16], fill=OIL)
    f = font(48); draw.text((cx-draw.textlength("VALVE", font=f)/2, y0+72), "VALVE", font=f, fill=(60,35,0))
    left_on = p <= 0.5
    for (x, on, label) in [(300, left_on, "EXTEND"), (780, not left_on, "RETRACT")]:
        col = OIL if on else (70, 84, 106)
        draw.line([x, y0-170, x, y0-30], fill=col, width=16)
        draw.polygon([(x-26, y0-64), (x+26, y0-64), (x, y0-8)], fill=col)
        draw.text((x-draw.textlength(label, font=f)/2, y0-250), label, font=f, fill=col if on else MUTED)
    draw.text(((W-draw.textlength("PUMP", font=f))/2, y1+50), "PUMP →", font=f, fill=MUTED)

def frame(t):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    acc, idx, local = 0.0, 0, 0.0
    for i, (dur, _) in enumerate(SCENES):
        if t < acc + dur: idx, local = i, (t - acc) / dur; break
        acc += dur
    else:
        idx, local = len(SCENES)-1, 1.0
    p = min(1.0, local * 1.15)
    ease = 1 - (1-p)**2
    if idx == 0:
        header(d, "THIS OIL LIFTS 10 TONS"); excavator(d, ease)
    elif idx == 1:
        header(d, "INSIDE THE CYLINDER"); cylinder_scene(d, ease)
    elif idx == 2:
        header(d, "PRESSURE × AREA = FORCE"); formula_scene(d, ease)
    elif idx == 3:
        header(d, "ONE VALVE DECIDES"); valve_scene(d, local)
    else:
        header(d, "NOT STEEL. OIL.", GREEN); excavator(d, 1.0)
        f = font(52); t2 = "FOLLOW FOR THE NEXT MACHINE"
        d.text(((W-d.textlength(t2, font=f))/2, 360), t2, font=f, fill=WHITE)
    caption(d, SCENES[idx][1])
    # progress bar
    d.rectangle([0, H-14, W * t / TOTAL, H], fill=OIL)
    return img

def audio_seconds(path):
    """Duration of an audio file in seconds; exits if it cannot be read."""
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a:0",
         "-show_entries", "stream=codec_type:format=duration",
         "-of", "default=noprint_wrappers=1", path],
        capture_output=True, text=True)
    info = dict(ln.split("=", 1) for ln in res.stdout.splitlines() if "=" in ln)
    try:
        if res.returncode == 0 and info["codec_type"] == "audio":
            return float(info["duration"])
    except (KeyError, ValueError):
        pass
    sys.exit(f"cannot read audio from {path!r} {res.stderr.strip()}")


def render(out, audio=None):
    """Stream PIL frames into ffmpeg; optionally mux a voiceover track."""
    for tool in ["ffmpeg", "ffprobe"] if audio else ["ffmpeg"]:
        if shutil.which(tool) is None:
            sys.exit(f"{tool} not found: install it and add it to PATH")
    n = round(TOTAL * FPS)
    if audio:
        length = audio_seconds(audio)
        # half a second of slack for encoder padding
        if length > TOTAL + 0.5:
            sys.exit(f"voiceover is {length:.1f}s, video is {TOTAL:.1f}s: "
                     "shorten the audio or lengthen SCENES")
    first = frame(0)  # fail on font problems before ffmpeg starts
    cmd = ["ffmpeg", "-loglevel", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if audio:
        cmd += ["-i", audio, "-map", "0:v", "-map", "1:a",
                "-c:a", "aac", "-af", "apad", "-shortest"]
    else:
        cmd += ["-an"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", "19", "-preset", "medium", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        proc.stdin.write(first.tobytes())
        for i in range(1, n):
            proc.stdin.write(frame(i / FPS).tobytes())
        proc.stdin.close()
    except BrokenPipeError:
        pass  # ffmpeg exited early; its error is already on stderr
    if proc.wait() != 0:
        sys.exit("ffmpeg failed (see the error above)")
    print("rendered", out, "frames", n, "duration", round(n / FPS, 2))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("output", help="output MP4 path")
    parser.add_argument("--audio", help="optional voiceover file to mux in")
    args = parser.parse_args()
    render(args.output, args.audio)

if __name__ == "__main__":
    main()
