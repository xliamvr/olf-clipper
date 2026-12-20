# OLF Viral Clipper (ORPHEUS)

- Use this skill for any clipping/clipper request: turning a long YouTube video, podcast, stream or local file into vertical clips for TikTok, Instagram Reels and YouTube Shorts, including campaign clips for ORPHEUS.
- This is Olympus Forge's own hybrid skill. It combines audience-signal moment ranking (Most Replayed heatmap + timestamped comments) with a download/subtitle/render pipeline, and adds what both source skills lacked: hook scoring and hook banner, word-by-word Indonesian captions in the safe zone, 9:16 reframing, loudness normalization, and a post-ready package. See `references/ATTRIBUTION.md`.
- Scripts live in `~/workspace/custom-skills/olf_viral_clipper/scripts/` and use only the Python standard library plus ffmpeg (with libass). No API keys anywhere.
- All-role by design: Liam clips on campaign platforms (MotionClip, Konten.com, Ternak Klip, Wedluence and similar) and the genre changes per campaign — game, film, YouTube creator, podcast, facts. Everything posts to one account, packaged as a clip hub with labelled series pillars. Read `references/genre-playbooks.md` for per-genre moment/layout/hook rules and `references/campaign-platforms.md` for the per-campaign registry; never invent a platform's rules, fill the registry from the actual brief.

## Rights gate, before anything else

- Confirm the source is clip-able: an official clipper campaign, the user's own video, or explicit creator permission. Record the campaign rules when they exist: allowed platforms, required credit/hashtag/link, minimum/maximum duration, forbidden edits, payout terms.
- Campaign rules override every default in this skill.
- Never present a clip as original work. Every deliverable carries source credit: creator name, original title, original link.
- If rights are unclear, stop and ask Liam. Do not download first and ask later.

## Campaign intake and anti-duplicate archive

- For every campaign brief, fill the registry in `references/campaign-platforms.md` (duration, credit, hashtag, watermark, exclusivity, payout, deadline) from the brief itself. Ask Liam once, together, for anything missing that changes the edit.
- Turn the brief into `campaign.json` (shape: `references/contoh-campaign.json`) and validate it before rendering; fix every error, then work from the numbered checklist it writes. After writing the caption, verify it the same way, and compute the submit deadline from the actual post time:

```text
python3 ~/workspace/custom-skills/olf_viral_clipper/scripts/campaign_check.py check campaign.json
python3 ~/workspace/custom-skills/olf_viral_clipper/scripts/campaign_check.py caption campaign.json caption.txt
python3 ~/workspace/custom-skills/olf_viral_clipper/scripts/campaign_check.py deadline campaign.json --posted "2026-12-20 19:05"
```

- Before rendering, check the archive so the same moment is never clipped twice for the account, even across platforms; add every finished clip to it:

```text
python3 ~/workspace/custom-skills/olf_viral_clipper/scripts/clip_archive.py check clips-arsip.jsonl <source_id> START END "judul clip"
python3 ~/workspace/custom-skills/olf_viral_clipper/scripts/clip_archive.py add clips-arsip.jsonl <source_id> START END "judul clip" --campaign MotionClip --account <akun>
```

## Intake

- Lock the brief: source link or file, target platform(s), number of clips, duration band (default 20-60 seconds), language of captions (default Bahasa Indonesia), credit line, deadline.
- Defaults when Liam does not specify: 5 candidate moments ranked, top 3 rendered, 1080x1920, captions on, hook banner on.

## Acquire source and transcript

- Check tools first, before any download: run `python3 scripts/preflight.py` from this skill's folder (python, ffmpeg/ffprobe, libass subtitles filter, yt-dlp, JS runtime). Fix every FAIL it prints, then re-run until PASS. If `yt-dlp` is missing, install it into the workspace venv (`python3 -m venv ~/workspace/.venv-clipper && ~/workspace/.venv-clipper/bin/pip install yt-dlp`) instead of touching the system Python. Current yt-dlp also needs a JavaScript runtime for YouTube: pass `--js-runtimes node` (or deno/bun, whichever preflight found).
- Download at most 1080p, prefer mp4/m4a, and fetch subtitles in Indonesian first, then English, including auto-captions as fallback.
- If no subtitles exist, transcribe the audio with word timestamps (use the transcribe_recordings skill, or faster-whisper `small` int8 with VAD in the workspace venv — model downloads once, about 500 MB) — word-level timing is required for captions, sentence-level SRT alone is not enough for the karaoke highlight; when only SRT exists, distribute each line's words evenly across its timestamps and say so in the report. Automatic transcription mishears slang and names: offer word fixes, never silently ship a wrong name.
- Keep the original file untouched; all cuts are new files under `~/workspace/clips/<source-slug>/`.

## Mine and rank moments

Collect candidates from every available signal, then score them; never pick by gut alone.

1. **Most Replayed heatmap** (when YouTube exposes it): peaks are real audience behaviour, weight them highest. Absent on new/small videos — that is normal, not a failure.
2. **Timestamped comments**: clusters of timestamps, repeated quotes, strong reactions mark moments viewers already clip mentally.
3. **Volume + chat spikes** (long streams/VODs, where heatmap is usually absent): loudness jumps mark shouting/laughter/clutch moments, chat-replay density marks where chat exploded. Get 0-10 scores from the helper and feed them as `volume`/`chat` signals:

```text
python3 ~/workspace/custom-skills/olf_viral_clipper/scripts/audio_peaks.py vod.mp4 --json peaks.json
python3 ~/workspace/custom-skills/olf_viral_clipper/scripts/audio_peaks.py --chat chat.live_chat.json --json chat.json
```

4. **Transcript scoring** by reading the full transcript: hook strength of the opening line, payoff completeness, emotion/surprise, standalone clarity without prior context, one clear topic.
5. Penalize mid-thought starts, endings before the payoff, moments that need five minutes of context, overlapping speakers, and noisy audio.

Write candidates to JSON and rank them with the helper; it renormalizes weights when a signal is missing and suppresses near-duplicate overlaps:

```text
python3 ~/workspace/custom-skills/olf_viral_clipper/scripts/rank_moments.py candidates.json --top 10
```

Each candidate: `id`, `start`, `end`, `title`, `signals` (heatmap, comments, volume, chat, hook, payoff, emotion, standalone, clarity; each 0-10 or omitted), `penalties` (mid_thought_start, weak_ending, needs_context).

Show Liam the ranked list with one-line reasons before rendering when the brief is exploratory; render straight away when he already said to produce the clips.

## Hook rules

- Always draft **3 hook variants** and recommend one: shocking (the strangest true fact, stated plainly), question (one the viewer must answer), big number (the most extreme true figure). Each variant names the visual for second 0-1. Facts must be verifiable; qualify uncertain numbers instead of inventing precision.

- The first 3 seconds decide the clip. Start on the strongest complete line, never on "jadi...", greetings, or context-setting. If the payoff line is stronger than the opening, consider a cold open: play the payoff line first with the hook banner, then the natural start — only when it does not distort meaning.
- Hook banner text: maximum 7 words, curiosity or stakes, no clickbait the clip does not pay off. Examples of shape, not templates to copy blindly: a number plus a mistake, a contradiction, a direct question the clip answers.
- End on the payoff or a loopable line. Cut trailing "ya kan", laughter tails longer than a beat, and dead air. Tighten internal silences longer than about 0.4 seconds when it does not break speech rhythm.
- Snap every cut to word boundaries: never start or end mid-word.

## Captions

- Word-by-word highlight, 3 words per group, uppercase, spoken word in gold, parked above the bottom UI safe zone (the helper already sets margins for 1080x1920).
- Captions in the audience's language: translate English speech to natural spoken Bahasa Indonesia, keep names/terms accurate, shorten rather than literal-translate when reading speed demands it. Bilingual two-line captions only when Liam asks; they halve readability on a phone.
- Build the ASS file from word timestamps relative to the clip start:

```text
python3 ~/workspace/custom-skills/olf_viral_clipper/scripts/make_captions.py words.json clip.ass --hook "HOOK TEXT HERE"
```

- Two caption styles: `highlight` (spoken word gold, default) and `--style karaoke` (colour sweep across each word). Grouping is phrase-aware: chunks break at sentence ends, speech gaps over 0.6s, or the word/char limit, never mid-phrase.

- Caption file path must contain no spaces or colons when handed to ffmpeg; keep clip folders space-free.

## Render

```text
python3 ~/workspace/custom-skills/olf_viral_clipper/scripts/render_clip.py source.mp4 START END out.mp4 --mode crop --captions clip.ass
```

- `--mode crop`: centre-crop 9:16 for a single speaker near frame centre. Check sampled frames first; if the face sits off-centre, pre-crop with an explicit x offset or switch mode.
- `--mode blur`: blurred-canvas layout keeping the full 16:9 frame. Use for two speakers, screen recordings, charts, or on-screen text that cropping would destroy.
- `--mode stack --cam x,y,w,h`: facecam panel on top, full-width main frame below (gameplay/HUD never cropped). The stream/game default. `--cam` is the facecam box as frame fractions (top-right cam ≈ `0.72,0.0,0.28,0.32`); sample a frame and measure it, never guess blindly.
- `--mode follow`: 9:16 crop that follows the face (podcast/just-chatting/IRL single speaker). Needs OpenCV in the clipper venv (`pip install opencv-python-headless`); without it the script errors honestly — fall back to stack/crop, never claim tracking that did not happen.
- Campaign overlays, only when the brief asks: `--watermark "TEXT"` or `--watermark-logo logo.png` (bottom-right safe zone), `--disclosure "TEXT" --disclosure-secs 4` (opening seconds, top safe zone). Default off; Indonesian campaign rules come from the brief, not from foreign ad law.
- The renderer re-encodes (frame-accurate cuts, unlike stream-copy), outputs 1080x1920 H.264 + AAC, loudness-normalized to about -14 LUFS for phone playback, faststart enabled.
- Silence removal, b-roll and zoom punches are upgrades to add per brief, not defaults; say plainly when a clip would benefit and what it costs in time.

## Cover, series parts, and platform variants

- Cover per clip: most detailed candidate frame plus big title and the pillar label band, so the profile grid stays navigable across genres. Prefer a clean source frame; on a finished clip pass `--after 3.5` so the burned hook banner does not collide with the cover title:

```text
python3 ~/workspace/custom-skills/olf_viral_clipper/scripts/make_cover.py clip.mp4 "JUDUL COVER" cover.jpg --series PODCAST --after 3.5
```

- Long source that must run as a series: split into labelled PART 1/2/3 with boundaries snapped to silences between sentences, never mechanical mid-word cuts:

```text
python3 ~/workspace/custom-skills/olf_viral_clipper/scripts/split_series.py source.mp4 parts/ --per 45
```

- Other shapes (WhatsApp Status, 1:1 feed, 16:9) only when the campaign allows multi-posting; some campaigns require exclusivity:

```text
python3 ~/workspace/custom-skills/olf_viral_clipper/scripts/export_variants.py clip.mp4 variants/
```

## QC before delivery

- Run the QA gate and look at its contact sheet; report PASS/WARN/FAIL honestly, fix FAILs and re-run:

```text
python3 ~/workspace/custom-skills/olf_viral_clipper/scripts/qa_clip.py clip.mp4 --sheet sheet.jpg
```

- House rules: first frame already looks like the finished clip (it becomes the cover/autoplay frame), hook readable inside the first 2 seconds, text/face/key numbers clear of the top ~14% and bottom ~20% platform UI, captions at least ~56px, last frame held about 0.5s so the loop does not feel cut, no flashing faster than 3x/second.
- Probe every output: 1080x1920, duration inside the band, audio present.
- Extract frames at start, middle and end and actually look at them: face not cut off, captions readable and clear of platform UI zones (bottom ~25%, right rail), hook banner legible, no black frames.
- Listen-check boundaries when possible: first word complete, last word complete, no clipped syllables.
- Verify credit line, title, caption and hashtags match campaign rules exactly — run `campaign_check.py caption` instead of eyeballing it.

## Deliverable package

Per clip, hand Liam: the MP4 and cover, plus a ready-to-post block — title (hook-first, under 60 characters), caption with source credit and original link (exact campaign credit/hashtag/tag when the brief has them), 3-5 hashtags (niche first, no #fyp spam), one pinned-comment question that invites replies, suggested posting time only when asked, and the moment's score with its one-line reason. Report honestly which signals were available (heatmap present or not) and any approximation made (for example word timing estimated from SRT).

## Failure log

- YouTube download died with HTTP 403 on every player API (seen 2026-12-19, yt-dlp 2026.12.12, NASA video): first retry with `--js-runtimes node`; if 403 persists it is usually the network/IP being refused, not the clip scripts. Do not loop retries. Fall back in order: (1) the campaign's own download link or the creator's file, (2) a local file Liam uploads, (3) report the block honestly with the exact error. Local-file clipping is unaffected.
- Hook banner overflowed the frame width when long. Fix: wrap to at most 18 characters per line, max 3 lines (already in make_captions.py).
- Stream-copy cuts land on keyframes, not the chosen frame. Fix: always re-encode.
- Caption file paths with spaces/colons break the ffmpeg subtitles filter. Fix: space-free clip folders.
- Add new entries here as symptom -> cause -> fix whenever a render bites.

## What this skill deliberately adds over its sources

- Hook scoring, hook banner and cold-open option (neither source had them).
- Word-by-word highlighted captions in Bahasa Indonesia inside the safe zone (source captions were bilingual sentence lines at the frame bottom).
- Vertical 9:16 reframing with a blur-canvas fallback (the chapter clipper kept landscape).
- Transcript-signal fallback ranking when no heatmap exists (the heatmap clipper depended on it).
- Frame-accurate re-encode, loudness normalization, QC frame checks, campaign-rights gate and source-credit package.
