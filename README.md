# OLF Clipper

Skill Muse untuk Olympus Forge (divisi ORPHEUS): mengubah video panjang
(YouTube, podcast, stream, file lokal) menjadi clip vertikal 9:16 siap
posting untuk TikTok, Instagram Reels, dan YouTube Shorts.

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
- Paket siap posting: judul, caption berkredit sumber, hashtag.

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
