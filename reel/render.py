"""Render reel ODIS dari <episode>/scenes.html (tt/ig 9:16, feed 4:5).

python render.py <episode> preview [tt|ig|feed]  -> PNG per adegan + cek zona aman + lembar kontak
python render.py <episode> video   [tt|ig|feed]  -> MP4 (narasi + musik + efek) lalu disalin ke folder tujuan

ep.json: "scenes": [[kata, ke_n, geser], ...] awal adegan 2..N; "keys": {nama: [kata, ke_n, geser]};
         "out": nama file; "dest": (opsional) folder salinan hasil, relatif ke folder induk kit; "music": mp3 relatif ke kit (opsional); "ticks": jumlah bunyi ketik.
"""
import json, pathlib, re, shutil, subprocess, sys, wave
import imageio_ffmpeg
from playwright.sync_api import sync_playwright

FF = imageio_ffmpeg.get_ffmpeg_exe()
kit = pathlib.Path(__file__).resolve().parent.parent
ep = pathlib.Path(sys.argv[1]).resolve()
mode = sys.argv[2] if len(sys.argv) > 2 else "preview"
VAR = sys.argv[3] if len(sys.argv) > 3 else "tt"
cfg = json.load(open(ep / "ep.json", encoding="utf-8"))
out = kit / "_output" / cfg["out"]; out.mkdir(parents=True, exist_ok=True)
FPS = 30
VH = 1350 if VAR == "feed" else 1920
SAFE = {"tt": (64, 230, 870, 1480), "ig": (60, 220, 960, 1500), "feed": (48, 48, 1032, 1302)}[VAR]
words = json.load(open(ep / "words.json", encoding="utf-8"))
with wave.open(str(ep / "narasi.wav")) as w:
    ndur = w.getnframes() / w.getframerate()
lw = [re.sub(r"[.,?!:;]", "", x[0]).lower() for x in words]


def at(spec):
    word, n, off = spec
    idx = [i for i, x in enumerate(lw) if x == word.lower()]
    return round(words[idx[n - 1]][1] + off, 3)


total = round(ndur + 2.0, 2)
SC = [0] + [at(s) for s in cfg["scenes"]] + [total]
KEY = {k: at(v) for k, v in cfg.get("keys", {}).items()}
inject = (f"window.VAR={json.dumps(VAR)};window.KEY={json.dumps(KEY)};window.SC={json.dumps(SC)};"
          f"window.WORDS={json.dumps(words, ensure_ascii=False)};")
CEK = """([L,T,R,B]) => [...document.querySelectorAll('.sc, .top, #sub')]
  .filter(s => getComputedStyle(s).opacity > 0.5)
  .flatMap(s => [...s.querySelectorAll('*')]).filter(e => e.children.length===0 && e.tagName!=='IMG' && !e.closest('.deco') && getComputedStyle(e).opacity>0.3)
  .map(e => [e.className||e.tagName, e.getBoundingClientRect()])
  .filter(([n,r]) => r.width>0 && (r.left<L||r.top<T||r.right>R||r.bottom>B))
  .map(([n,r]) => n+' '+[r.left,r.top,r.right,r.bottom].map(Math.round))"""

AUDIO_ONLY = mode == "audio"
if AUDIO_ONLY:
    mode = "video"
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge")
    pg = b.new_page(viewport={"width": 1080, "height": VH})
    pg.add_init_script(inject)
    pg.goto((ep / "scenes.html").as_uri())
    pg.wait_for_timeout(700)
    if mode == "preview":
        times = []
        for k in range(len(SC) - 1):
            times += [SC[k] + 0.62 * (SC[k + 1] - SC[k])]
        times += [SC[-2] + 0.3 * (SC[-1] - SC[-2]) - 0.6] if False else []
        shots = []
        for k, t in enumerate(times, 1):
            pg.evaluate(f"setT({t})")
            f = out / f"prev-{VAR}-{k}.png"
            pg.screenshot(path=str(f)); shots.append(f)
            bad = pg.evaluate(CEK, list(SAFE))
            print(f"{VAR} adegan {k} t={t:.1f}", "OK" if not bad else f"DI LUAR ZONA AMAN: {bad}")
        from PIL import Image
        tw = 300; th = int(VH * tw / 1080)
        sheet = Image.new("RGB", (len(shots) * (tw + 10) + 10, th + 20), "#888")
        for i, f in enumerate(shots):
            sheet.paste(Image.open(f).resize((tw, th)), (10 + i * (tw + 10), 10))
        sheet.save(out / f"sheet-{VAR}.png")
        print("lembar", out / f"sheet-{VAR}.png", "| SC", SC)
    elif not AUDIO_ONLY:
        fr = out / f"frames-{VAR}"
        shutil.rmtree(fr, ignore_errors=True); fr.mkdir()
        n = int(total * FPS)
        for f in range(n):
            pg.evaluate(f"setT({f / FPS})")
            pg.screenshot(path=str(fr / f"f{f:04d}.jpg"), type="jpeg", quality=93)
    b.close()

if mode == "video":
    import numpy as np
    silent = out / f"silent-{VAR}.mp4"
    if not AUDIO_ONLY: subprocess.run([FF, "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(out / f"frames-{VAR}" / "f%04d.jpg"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium", "-threads", "2", str(silent)], check=True)
    name = {"tt": "tiktok-9x16", "ig": "instagram-reels-9x16", "feed": "facebook-threads-4x5"}[VAR]
    final = out / f"{cfg['out']}-{name}.mp4"
    sr, n = 48000, int(total * 48000)
    tmp = out / "tmp"; tmp.mkdir(exist_ok=True)
    subprocess.run([FF, "-y", "-loglevel", "error", "-i", str(ep / "narasi.wav"), "-ar", str(sr), "-ac", "1",
                    "-af", f"apad,atrim=0:{total}", str(tmp / "v.wav")], check=True)
    mus = kit / cfg["music"] if cfg.get("music") else None
    if mus and mus.exists():
        subprocess.run([FF, "-y", "-loglevel", "error", "-i", str(mus), "-ar", str(sr), "-ac", "1",
                        "-af", f"apad,atrim=0:{total},afade=t=in:d=0.5,afade=t=out:st={total - 1.8}:d=1.8", str(tmp / "m.wav")], check=True)
    else:  # tanpa musik latar: isi hening
        with wave.open(str(tmp / "m.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(b"\0\0" * n)

    def rd(p):
        with wave.open(str(p)) as w:
            return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    v = np.pad(rd(tmp / "v.wav"), (0, n))[:n]
    m = np.pad(rd(tmp / "m.wav"), (0, n))[:n]
    rng = np.random.default_rng(7)
    fx = np.zeros(n, np.float32)

    def add(sig, t0):
        i = int(t0 * sr); j = min(n, i + len(sig))
        if 0 <= i < n:
            fx[i:j] += sig[: j - i]

    def whoosh(d=0.42):
        k = int(d * sr)
        x = np.convolve(rng.standard_normal(k), np.ones(25) / 25, "same")
        return (x * np.sin(np.pi * np.linspace(0, 1, k)) ** 2 * 0.5).astype(np.float32)

    def tone(f, d, decay, amp):
        k = int(d * sr); x = np.arange(k) / sr
        return (np.sin(2 * np.pi * f * x * (1 + 1.5 * x)) * np.exp(-x * decay) * amp).astype(np.float32)

    def tick(amp=0.05):
        k = int(0.02 * sr)
        return (rng.standard_normal(k) * np.exp(-np.arange(k) / sr * 300) * amp).astype(np.float32)
    for t0 in SC[1:-1]:
        add(whoosh(), t0 + 0.02)
    if cfg.get("ticks"):
        ts = at(cfg["ticks_at"]) if cfg.get("ticks_at") else SC[1]
        for c in range(cfg["ticks"]):
            add(tick(), ts + 0.25 + c * 0.033)
    for kk in cfg.get("dings", []):
        add(tone(1320, 0.12, 30, 0.13), KEY[kk] + 0.02)
    if "cta" in KEY:
        add(tone(980, 0.25, 12, 0.3), KEY["cta"])
    env = np.convolve(np.abs(v), np.ones(4800) / 4800, "same")
    duck = np.convolve(np.where(env > 0.01, 0.12, 0.28), np.ones(9600) / 9600, "same")
    mix = v * 1.15 + m * duck + fx
    mix /= max(1.0, np.abs(mix).max() / 0.95)
    with wave.open(str(tmp / "mix.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    subprocess.run([FF, "-y", "-loglevel", "error", "-i", str(silent), "-i", str(tmp / "mix.wav"), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", str(total), str(final)], check=True)
    shutil.rmtree(out / f"frames-{VAR}", ignore_errors=True)
    dest = kit.parent / cfg["dest"] if cfg.get("dest") else out
    dest.mkdir(parents=True, exist_ok=True)
    if dest != out: shutil.copy2(final, dest / final.name)
    r = subprocess.run([sys.executable, str(kit / "audit_zona_aman.py"), str(dest / final.name), "8", VAR], capture_output=True, text=True)
    print("ok", dest / final.name, final.stat().st_size, "bytes", total, "s |", r.stdout.strip().splitlines()[0] if r.stdout else r.stderr[-300:])
