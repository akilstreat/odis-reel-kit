"""Narasi reel ODIS (Microsoft Ardi, edge-tts) + waktu per kata, dari <episode>/ep.json.

python narasi.py <folder episode>  -> <episode>/narasi.wav dan <episode>/words.json

ep.json: "teks" (ejaan untuk suara), "rate" (mis. "+12%"),
         "gabung": [["a i", "AI"], ...]  frasa ucapan -> kata tampil subtitle,
         "tampil": {"kata": "Tampil"}     ganti satu kata (dengan tanda baca).
"""
import asyncio, json, pathlib, re, subprocess, sys
import edge_tts, imageio_ffmpeg

ep = pathlib.Path(sys.argv[1]).resolve()
cfg = json.load(open(ep / "ep.json", encoding="utf-8"))
TEKS = cfg["teks"]


def bare(s):
    return re.sub(r"[.,?!:;]", "", s).lower()


async def main():
    com = edge_tts.Communicate(TEKS, "id-ID-ArdiNeural", rate=cfg.get("rate", "+12%"), boundary="WordBoundary")
    mp3 = ep / "narasi.mp3"
    words = []
    with open(mp3, "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                s = ch["offset"] / 1e7
                words.append([ch["text"], round(s, 2), round(s + ch["duration"] / 1e7, 2)])
    toks = TEKS.split()
    out, i = [], 0
    for w in words:
        while i < len(toks) and bare(toks[i]) != bare(w[0]):
            i += 1
        out.append([toks[i] if i < len(toks) else w[0], w[1], w[2]])
        i += 1
    # gabungkan frasa ucapan menjadi satu kata tampil
    for frasa, tampil in cfg.get("gabung", []):
        fw = frasa.split()
        k = 0
        while k <= len(out) - len(fw):
            if [bare(x[0]) for x in out[k:k + len(fw)]] == fw:
                tail = re.sub(r"^.*?([.,?!:;]*)$", r"\1", out[k + len(fw) - 1][0])
                out[k:k + len(fw)] = [[tampil + tail, out[k][1], out[k + len(fw) - 1][2]]]
            k += 1
    tm = cfg.get("tampil", {})
    for w in out:
        b = re.sub(r"[.,?!:;]+$", "", w[0])
        if b in tm:
            w[0] = tm[b] + w[0][len(b):]
    json.dump(out, open(ep / "words.json", "w", encoding="utf-8"), ensure_ascii=False)
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-i", str(mp3), "-ar", "48000", "-ac", "1",
                    str(ep / "narasi.wav")], check=True)
    print(len(out), "kata, akhir", out[-1][2], "dtk")
    print(" ".join(f"{w[0]}@{w[1]}" for w in out))


asyncio.run(main())
