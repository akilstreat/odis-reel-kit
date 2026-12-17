# ODIS Reel Kit

Alat sederhana untuk membuat video reel vertikal (TikTok, Instagram Reels, feed 4:5) dari **satu file HTML**. Narasi suara dibuat otomatis, subtitle mengikuti waktu tiap kata, lalu hasilnya dicek agar teks tidak tertutup tombol aplikasi.

Dibuat dan dipakai oleh [Orca Digital Solution (ODIS)](https://orcadigitalsolution.com), Balikpapan, untuk konten tips kerja kantor di media sosial.

## Cara kerja

```
ep.json (naskah)  ──►  narasi.py  ──►  narasi.wav + words.json (waktu per kata)
scenes.html (adegan) ─┐
                      └──►  render.py  ──►  PNG pratinjau / MP4 + audit zona aman
```

1. **`ep.json`** berisi naskah narasi, pembagian adegan, dan titik animasi (kata kunci).
2. **`narasi.py`** membuat suara narasi dengan edge-tts (suara `id-ID-ArdiNeural`) dan mencatat waktu tiap kata.
3. **`scenes.html`** adalah tampilan adegan. Animasi diatur oleh `common.js` berdasarkan waktu kata.
4. **`render.py`** merekam halaman dengan Playwright, menggabungkan narasi, musik latar (opsional), dan efek suara, lalu menjalankan `audit_zona_aman.py`.

## Persiapan

Butuh Python 3.10+ dan browser Microsoft Edge (dipakai Playwright lewat `channel="msedge"`).

```bash
pip install -r requirements.txt
```

## Mencoba contoh

```bash
cd reel
python narasi.py contoh-surat-cuti
python render.py contoh-surat-cuti preview tt   # PNG per adegan + cek zona aman
python render.py contoh-surat-cuti video tt     # MP4 9:16 untuk TikTok
```

Hasil tersimpan di `_output/<nama>/`. Varian lain: `ig` (Instagram Reels 9:16) dan `feed` (4:5).

## Membuat episode baru

1. Salin folder `reel/contoh-surat-cuti` dengan nama baru.
2. Ubah `teks` di `ep.json`, lalu jalankan `narasi.py`.
3. Sesuaikan `scenes` (kata pembuka tiap adegan) dan `keys` (titik animasi) di `ep.json`.
4. Edit `scenes.html`, cek dengan mode `preview`, lalu render `video`.

## Musik latar (opsional)

Isi `"music": "musik/<file>.mp3"` di `ep.json`. File musik **tidak disertakan** di repo ini. Pakai musik yang lisensinya Anda miliki. `musik/pilih_musik.py` dapat memilih lagu secara bergilir dari `musik/katalog.json` (lihat `katalog.contoh.json`).

## Zona aman

`audit_zona_aman.py` memeriksa apakah ada teks di luar area aman layar 1080×1920, yaitu area yang tidak tertutup nama akun, caption, dan tombol aplikasi.

```bash
python audit_zona_aman.py video.mp4 8 tt
```

## Lisensi dan aset

- Kode di repo ini memakai **lisensi MIT** (lihat `LICENSE`).
- Font **Plus Jakarta Sans** memakai SIL Open Font License 1.1 (lihat `fonts/OFL.txt`).
- Logo ODIS di `reel/logo_*.png` adalah merek Orca Digital Solution. Ganti dengan logo Anda sendiri bila memakai kit ini.
- Isi contoh (surat cuti) bersifat umum dan bukan nasihat hukum ketenagakerjaan.
