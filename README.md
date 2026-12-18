# OLF Clipper

Skill Muse untuk Olympus Forge (divisi ORPHEUS): clipper all-role untuk
campaign platform (MotionClip, Konten.com, Ternak Klip, Wedluence, dll)
dengan genre berganti-ganti — game, film, YouTube, podcast, fakta — semua
posting di satu akun sebagai clip hub dengan label seri per pilar.
Mengubah video panjang menjadi clip vertikal 9:16 siap posting untuk
TikTok, Instagram Reels, dan YouTube Shorts.

## Yang dilakukan skill ini

- **Ranking momen viral** dari sinyal penonton asli: heatmap Most Replayed,
  komentar bertimestamp, plus skor transkrip (hook, payoff, emosi, berdiri
  sendiri). Tetap jalan walau heatmap tidak tersedia.
- **Hook banner** 3 detik pertama dan opsi cold open dari kalimat payoff.
- **Subtitle Bahasa Indonesia kata-per-kata**, kata yang diucapkan menyala
  emas, posisi aman dari UI platform.
- **Render 1080×1920** dua mode: crop tengah untuk satu pembicara,
  blur-canvas untuk podcast dua orang / layar berisi teks.
- Potong frame-accurate, audio dinormalisasi, QC frame sebelum serah.
- Gerbang hak campaign dan kredit sumber wajib di setiap clip.
- Arsip anti-dobel: momen yang sama tidak pernah di-clip dua kali untuk
  akun yang sama, walau dari platform campaign berbeda.
- Cover otomatis dari frame paling detail + label seri per pilar.
- Seri PART 1/2/3 dengan batas potong menempel ke jeda kalimat.
- Varian semua platform: Status WA, feed 1:1, landscape 16:9.
- QA gate otomatis: resolusi, loudness, frame hitam/beku, contact sheet.
- Paket siap posting: judul, caption berkredit sumber, hashtag,
  komentar pancingan.

Script-nya hanya memakai Python standard library + ffmpeg (libass).
Tidak ada API key di mana pun.

## Pasang di Muse

Repo ini adalah paket skill-nya langsung. Clone lalu salin ke folder
custom-skills Muse tujuan:

```bash
git clone https://github.com/xliamvr/olf-clipper.git
mkdir -p ~/workspace/custom-skills
cp -r olf-clipper ~/workspace/custom-skills/olf_viral_clipper
rm -rf ~/workspace/custom-skills/olf_viral_clipper/.git
```

Lalu minta Muse tujuan memverifikasi skill `olf_viral_clipper` lewat
pencarian skill, dan tes render satu clip pendek. Instruksi lengkap untuk
agent ada di `SKILL.md`.

## Struktur

```text
SKILL.md                    SOP lengkap untuk agent
skill.yaml                  metadata skill Muse
scripts/rank_moments.py     ranking kandidat momen (JSON masuk, skor keluar)
scripts/make_captions.py    word timestamps -> caption ASS + hook banner
scripts/render_clip.py      render vertikal 1080x1920 crop/blur + loudnorm
scripts/clip_archive.py     arsip anti-dobel momen yang sudah di-clip
scripts/make_cover.py       cover frame terbaik + judul + label seri
scripts/split_series.py     seri PART 1/2/3, batas di jeda kalimat
scripts/export_variants.py  varian Status WA / 1:1 / 16:9
scripts/qa_clip.py          QA gate + contact sheet
references/genre-playbooks.md     playbook per genre + aturan satu akun
references/campaign-platforms.md  registry aturan per campaign
examples/                   contoh input JSON
references/ATTRIBUTION.md   kredit konsep sumber
```

## Contoh cepat

```bash
python3 scripts/rank_moments.py examples/candidates.example.json
python3 scripts/make_captions.py examples/words.example.json clip.ass --hook "Kesalahan paling mahal pemula"
python3 scripts/render_clip.py source.mp4 120 158 clip.mp4 --mode crop --captions clip.ass
```

## Aturan main

Hanya clip video dari campaign resmi, video sendiri, atau izin kreator.
Aturan campaign mengalahkan semua default skill ini. Setiap clip wajib
mencantumkan kredit kreator, judul asli, dan link sumber.

## Lisensi

MIT. Konsepnya terinspirasi dua proyek MIT lain; lihat
`references/ATTRIBUTION.md`. Kode di repo ini tulisan orisinal Olympus Forge.

xliamvr · Olympus Forge
