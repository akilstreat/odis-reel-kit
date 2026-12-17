"""Audit presisi video vertikal ODIS sebelum diposting.

Pemakaian:
    python audit_zona_aman.py <video.mp4> [jumlah_frame=8] [tt|ig|feed]

Profil zona aman: tt = TikTok 9:16, ig = Instagram/Facebook Reels 9:16, feed = 4:5 (1080x1350, Facebook & Threads).

Hasil: <video>_audit.png (lembar frame dengan zona aman merah) di folder yang sama.
Periksa: semua teks/elemen penting ada DI DALAM kotak merah, posisi kiri-kanan seimbang,
tidak ada ruang kosong besar di dalam zona aman, ukuran 1080x1920, durasi 15-45 detik.
"""
import re
import subprocess
import sys
import tempfile
import pathlib

import imageio_ffmpeg
from PIL import Image, ImageDraw

FF = imageio_ffmpeg.get_ffmpeg_exe()
# Zona aman TikTok/Reels 1080x1920: atas 230 (tab For You), kanan 210 (ikon like/komentar),
# bawah 440 (caption, nama akun, musik), kiri 64.
PROFIL = {"tt": (64, 230, 870, 1480), "ig": (60, 220, 960, 1500), "feed": (48, 48, 1032, 1302)}

vid = pathlib.Path(sys.argv[1])
n = int(sys.argv[2]) if len(sys.argv) > 2 else 8
prof = sys.argv[3] if len(sys.argv) > 3 else "tt"
info = subprocess.run([FF, "-i", str(vid)], capture_output=True, text=True).stderr
dur_m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", info)
dur = int(dur_m[1]) * 3600 + int(dur_m[2]) * 60 + float(dur_m[3])
size = re.search(r"Video:.*?(\d{3,4})x(\d{3,4})", info)
w, h = int(size[1]), int(size[2])
if h == 1350:
    prof = "feed"
SAFE = PROFIL[prof]
WANT = (1080, 1350) if prof == "feed" else (1080, 1920)
print(f"Ukuran {w}x{h} {'OK' if (w, h) == WANT else f'BUKAN {WANT[0]}x{WANT[1]}'} | durasi {dur:.1f} dtk "
      f"{'OK' if 15 <= dur <= 45 else 'DI LUAR 15-45 dtk'} | audio {'ada' if 'Audio:' in info else 'TIDAK ADA'}")

tw = 270
th = int(h * tw / w)
sx, sy = tw / w, th / h
sheet = Image.new("RGB", (n * (tw + 10) + 10, th + 20), "#777")
with tempfile.TemporaryDirectory() as td:
    for k in range(n):
        t = (k + 0.5) * dur / n
        f = pathlib.Path(td) / f"{k}.png"
        subprocess.run([FF, "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(vid), "-frames:v", "1",
                        "-vf", f"scale={tw}:{th}", str(f)], check=True)
        im = Image.open(f).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle([SAFE[0] * sx, SAFE[1] * sy, SAFE[2] * sx, SAFE[3] * sy], outline="red", width=2)
        d.text((4, th - 14), f"{t:.1f}s", fill="red")
        sheet.paste(im, (10 + k * (tw + 10), 10))
out = vid.with_name(vid.stem + "_audit.png")
sheet.save(out)
print("Lembar audit:", out)
