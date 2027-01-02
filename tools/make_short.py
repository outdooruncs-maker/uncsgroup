"""Narrated YouTube Short (1080x1920, 30 fps) from a spec in plans/shorts/: computer voice, captions that follow the
words, a new photo and title per beat. Photos live in assets/photos/shorts/;
for YouTube they must be Creative Commons (credited on screen) or public domain, not team, brand or press images.

    python3 tools/make_short.py plans/shorts/<spec>.json      -> out/shorts/<date>-<key>.mp4
    python3 tools/make_short.py plans/shorts/<spec>.json --ig -> out/shorts/<date>-<key>-ig.mp4 (1080x1350 Instagram and
                                                                 Facebook Reel; voice only, no YouTube Audio Library music)

Voice: Kokoro (Apache 2.0). `pip install kokoro-onnx soundfile`, and kokoro-v1.0.int8.onnx + voices-v1.0.bin from the
github.com/thewh1teagle/kokoro-onnx release "model-files-v1.0" in $KOKORO_DIR (default ../tts).
Each paper has its own voice (VOICES; a spec's `voice` overrides it).
Also writes <name>-sheet.jpg, one frame per beat, for checking.
A beat's `say` is the caption text; `speak` (optional, same number of sentences) is how the voice should read it.
Text stays clear of YouTube's buttons (right side and bottom 400 px). The file stays under the 3.8 MB browser upload cap. Music is added in YouTube Studio's editor.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import make_posts as m  # noqa: E402
import make_reels as r  # noqa: E402

W, H, FPS, SR = 1080, 1920, 30, 24000
TOP = 640           # photo panel starts here
CAP_Y = 1330        # center of the captions
GAP, TAIL = 0.22, 1.2
VOICES = {"sports": "am_michael", "news": "am_fenrir", "finance": "am_onyx", "game": "am_puck", "outdoor": "am_eric", "fun": "am_liam", "drip": "am_adam", "fashion": "af_bella", "casa": "af_sarah"}
PILL_Y, TITLE_Y = 150, 262
IG = "--ig" in sys.argv
if IG:
    H, TOP, CAP_Y, PILL_Y, TITLE_Y = 1350, 480, 985, 64, 166


def synth(spec):
    from kokoro_onnx import Kokoro
    d = Path(os.environ.get("KOKORO_DIR", ROOT.parent / "tts"))
    k = Kokoro(str(d / "kokoro-v1.0.int8.onnx"), str(d / "voices-v1.0.bin"))
    parts = []
    for b in spec["beats"]:
        a, sr = k.create(b.get("speak", b["say"]), voice=spec.get("voice") or VOICES[spec["paper"]], speed=spec.get("speed", 1.0), lang="en-us")
        on = np.where(np.abs(a) > 0.01)[0]
        parts.append(a[max(0, on[0] - 240):on[-1] + 1200])
    return parts


def chunks(text, dur):
    """Caption groups of up to 4 words, each word timed by its length and the pause after its punctuation."""
    ws = text.split()
    wt = [len(re.sub(r"\W", "", w)) * (2.2 if w[0].isdigit() else 1) + 1.6 + (5 if w[-1] in ".?!" else 2.5 if w[-1] in ",:" else 0) for w in ws]
    wt[-1] -= 5 if ws[-1][-1] in ".?!" else 0
    t, out, cur = 0.0, [], []
    for i, w in enumerate(ws):
        d = wt[i] / sum(wt) * dur
        cur.append((w, t, t + d))
        t += d
        if len(cur) == 4 or w[-1] in ".?!,:" or sum(len(x[0]) for x in cur) > 15:
            out.append(cur)
            cur = []
    return out + ([cur] if cur else [])


def caption(group, now, accent):
    im = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    size = 92
    while True:
        f = m.barlow(size)
        sp = f.getlength(" ")
        tw = sum(f.getlength(w) for w, _, _ in group) + sp * (len(group) - 1)
        if tw <= 760:
            break
        size -= 3
    x = (W - tw) / 2
    for w, a, b in group:
        on = a <= now < b
        d.text((x, 130), w, font=f, fill=(255, 214, 64, 255) if on else (255, 255, 255, 255), anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0, 235))
        x += f.getlength(w) + sp
    return im


def main():
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    p = m.PAPERS[spec["paper"]]
    accent = tuple(int(v + (255 - v) * 0.08) for v in m.hex_rgb(p["accent"]))
    r.RH = H
    audio, beats, t = [], [], 0.0
    for b, a in zip(spec["beats"], synth(spec)):
        gap = TAIL if b.get("end") else b.get("gap", GAP)
        dur = len(a) / SR
        beats.append((b, t, t + dur + gap, chunks(b["say"], dur)))
        audio += [a, np.zeros(int(gap * SR), np.float32)]
        t += dur + gap
    out = ROOT / "out" / "shorts"
    out.mkdir(parents=True, exist_ok=True)
    import soundfile as sf
    wav = out / f".voice-{os.getpid()}.wav"  # per run, so two renders never share a voice
    sf.write(wav, np.concatenate(audio), SR)

    logo = m.render_logo(spec["paper"], round(r.XH / p.get("xband", (0.0, 0.58))[1]))
    ph = H - TOP
    layers = []
    for b, *_ in beats:
        im = ImageOps.exif_transpose(Image.open(ROOT / "assets/photos/shorts" / b["photo"])).convert("RGB")
        z, (fx, fy) = b.get("zoom", 1.0), b["focus"]
        s = min(im.width / W, im.height / ph) / z
        cw, ch = W * s, ph * s
        x0 = max(min(im.width * fx - cw / 2, im.width - cw), 0)
        y0 = max(min(im.height * fy - ch / 2, im.height - ch), 0)
        photo = cv2.cvtColor(np.asarray(im.resize((W, ph), Image.LANCZOS, box=(x0, y0, min(x0 + cw, im.width), min(y0 + ch, im.height)))), cv2.COLOR_RGB2BGR)
        L = r.rgba_layer()
        d = ImageDraw.Draw(L)
        pw = logo.width + 2 * r.PILL_PAD
        y = PILL_Y
        d.rounded_rectangle([r.SAFE_X0, y, r.SAFE_X0 + pw, y + r.PILL_H], radius=22, fill=m.hex_rgb(p["card"]) + (255,))
        L.paste(logo, (r.SAFE_X0 + r.PILL_PAD, y + (r.PILL_H - r.XH) // 2 - round(p.get("xband", (0, .58))[0] * logo.height)), logo)
        if b.get("end"):
            d.text((r.SAFE_X1, y + r.PILL_H / 2), spec.get("site", r.SITE[spec["paper"]]), font=m.barlow(40, "Bold"), fill=(255, 255, 255, 255), anchor="rm")
        d.rectangle([0, TOP - 8, W, TOP], fill=accent + (255,))
        d.text((r.SAFE_X0, TOP - 22), b["credit"], font=m.serif(22, 500), fill=(200, 200, 200, 255), anchor="ls")
        L.alpha_composite(r.text_beat(b["title"], accent, 104, TITLE_Y, TOP - 64))
        layers.append((photo, L))

    dst = out / f"{spec['date']}-{spec['key']}{'-ig' if IG else ''}.mp4"
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-i", str(wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:v", "libx264", "-preset", "slow",
                           "-crf", "23", "-maxrate", "850k", "-bufsize", "2400k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(dst)],
                          stdin=subprocess.PIPE)
    sheet, shot = Image.new("RGB", (len(beats) * 370, round(360 * H / W)), "white"), set()
    for i in range(int(t * FPS)):
        now = i / FPS
        n = next(j for j, x in enumerate(beats) if now < x[2])
        b, a, e, cs = beats[n]
        photo, L = layers[n]
        f = np.zeros((H, W, 3), np.uint8)
        f[:] = r.BG[::-1]
        z = 1 + 0.09 * (now - a) / (e - a)
        M = cv2.getRotationMatrix2D((W / 2, ph * 0.45), 0, z)
        f[TOP:] = cv2.warpAffine(photo, M, (W, ph), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        im = Image.fromarray(f[:, :, ::-1]).convert("RGBA")
        im.alpha_composite(L)
        g = next((g for g in reversed(cs) if g[0][1] <= now - a), cs[0])
        im.alpha_composite(caption(g, now - a, accent), (0, CAP_Y - 130))
        if n not in shot and now >= (a + e) / 2:
            shot.add(n)
            sheet.paste(im.convert("RGB").resize((360, sheet.height)), (n * 370, 0))
        pr.stdin.write(np.asarray(im.convert("RGB"))[:, :, ::-1].tobytes())
    pr.stdin.close()
    pr.wait()
    wav.unlink()
    sheet.save(dst.with_name(dst.stem + "-sheet.jpg"), quality=88)
    print(f"wrote {dst} ({t:.1f} s, {dst.stat().st_size / 1e6:.1f} MB)", [round(x[1], 1) for x in beats])
    if t > 32 or dst.stat().st_size > 3.8e6:
        print("TOO LONG: cut words until it is under 32 s and 3.8 MB")


if __name__ == "__main__":
    main()
