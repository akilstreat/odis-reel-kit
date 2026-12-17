"""Pilih musik latar ODIS secara bergilir (lagu yang paling lama tidak dipakai di suasana itu).

Pakai dari skrip render:
    sys.path.insert(0, str(KIT / "musik")); from pilih_musik import pilih
    mp3 = pilih("hangat", "hari-guru-2026")      # kembalikan path mp3 + catat pemakaian
Suasana: hangat (peringatan, ucapan, haru), korporat (produk, B2B, pengumuman), lofi (tips santai, edukasi),
akustik (kenalan tim, cerita, behind the scenes), teknologi (tips AI, M365, Excel, demo layar).
Dari terminal:  python pilih_musik.py <suasana> <nama-konten>
"""
import datetime, json, pathlib, sys

HERE = pathlib.Path(__file__).parent
KAT = HERE / "katalog.json"


def pilih(suasana, konten=""):
    kat = json.load(open(KAT, encoding="utf-8"))
    calon = [k for k in kat if k["suasana"] == suasana]
    if not calon:
        raise ValueError(f"suasana '{suasana}' tidak ada; pilih: {sorted({k['suasana'] for k in kat})}")
    calon.sort(key=lambda k: (k["terakhir_dipakai"] or "", k["file"]))
    k = calon[0]
    k["terakhir_dipakai"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    k.setdefault("dipakai_untuk", []).append(konten)
    json.dump(kat, open(KAT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return HERE / k["file"]


if __name__ == "__main__":
    print(pilih(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ""))
