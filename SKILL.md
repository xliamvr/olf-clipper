# OLF Viral Clipper (ORPHEUS)

- Use this skill for any clipping/clipper request: turning a long YouTube video, podcast, stream or local file into vertical clips for TikTok, Instagram Reels and YouTube Shorts, including campaign clips for ORPHEUS.
- This is Olympus Forge's own hybrid skill. It combines audience-signal moment ranking (Most Replayed heatmap + timestamped comments) with a download/subtitle/render pipeline, and adds what both source skills lacked: hook scoring and hook banner, word-by-word Indonesian captions in the safe zone, 9:16 reframing, loudness normalization, and a post-ready package. See `references/ATTRIBUTION.md`.
- Scripts live in `~/workspace/custom-skills/olf_viral_clipper/scripts/` and use only the Python standard library plus ffmpeg (with libass). No API keys anywhere.

## Rights gate, before anything else

- Confirm the source is clip-able: an official clipper campaign, the user's own video, or explicit creator permission. Record the campaign rules when they exist: allowed platforms, required credit/hashtag/link, minimum/maximum duration, forbidden edits, payout terms.
- Campaign rules override every default in this skill.
- Never present a clip as original work. Every deliverable carries source credit: creator name, original title, original link.
- If rights are unclear, stop and ask Liam. Do not download first and ask later.

## Intake

- Lock the brief: source link or file, target platform(s), number of clips, duration band (default 20-60 seconds), language of captions (default Bahasa Indonesia), credit line, deadline.
- Defaults when Liam does not specify: 5 candidate moments ranked, top 3 rendered, 1080x1920, captions on, hook banner on.

## Acquire source and transcript

- Check tools first: `ffmpeg -filters | grep subtitles` must show the subtitles filter (libass). If `yt-dlp` is missing, install it into the workspace venv (`python3 -m venv ~/workspace/.venv-clipper && ~/workspace/.venv-clipper/bin/pip install yt-dlp`) instead of touching the system Python.
- Download at most 1080p, prefer mp4/m4a, and fetch subtitles in Indonesian first, then English, including auto-captions as fallback.
- If no subtitles exist, transcribe the audio with word timestamps (use the transcribe_recordings skill) — word-level timing is required for captions, sentence-level SRT alone is not enough for the karaoke highlight; when only SRT exists, distribute each line's words evenly across its timestamps and say so in the report.
- Keep the original file untouched; all cuts are new files under `~/workspace/clips/<source-slug>/`.

## Mine and rank moments

Collect candidates from every available signal, then score them; never pick by gut alone.

1. **Most Replayed heatmap** (when YouTube exposes it): peaks are real audience behaviour, weight them highest. Absent on new/small videos — that is normal, not a failure.
2. **Timestamped comments**: clusters of timestamps, repeated quotes, strong reactions mark moments viewers already clip mentally.
3. **Transcript scoring** by reading the full transcript: hook strength of the opening line, payoff completeness, emotion/surprise, standalone clarity without prior context, one clear topic.
4. Penalize mid-thought starts, endings before the payoff, moments that need five minutes of context, overlapping speakers, and noisy audio.

Write candidates to JSON and rank them with the helper; it renormalizes weights when a signal is missing and suppresses near-duplicate overlaps:

```text
python3 ~/workspace/custom-skills/olf_viral_clipper/scripts/rank_moments.py candidates.json --top 10
```

Each candidate: `id`, `start`, `end`, `title`, `signals` (heatmap, comments, hook, payoff, emotion, standalone, clarity; each 0-10 or omitted), `penalties` (mid_thought_start, weak_ending, needs_context).

Show Liam the ranked list with one-line reasons before rendering when the brief is exploratory; render straight away when he already said to produce the clips.

## Hook rules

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

- Caption file path must contain no spaces or colons when handed to ffmpeg; keep clip folders space-free.

## Render

```text
python3 ~/workspace/custom-skills/olf_viral_clipper/scripts/render_clip.py source.mp4 START END out.mp4 --mode crop --captions clip.ass
```

- `--mode crop`: centre-crop 9:16 for a single speaker near frame centre. Check sampled frames first; if the face sits off-centre, pre-crop with an explicit x offset or switch mode.
- `--mode blur`: blurred-canvas layout keeping the full 16:9 frame. Use for two speakers, screen recordings, charts, or on-screen text that cropping would destroy.
- The renderer re-encodes (frame-accurate cuts, unlike stream-copy), outputs 1080x1920 H.264 + AAC, loudness-normalized to about -14 LUFS for phone playback, faststart enabled.
- Face-tracking crop, silence removal, b-roll and zoom punches are upgrades to add per brief, not defaults; say plainly when a clip would benefit and what it costs in time.

## QC before delivery

- Probe every output: 1080x1920, duration inside the band, audio present.
- Extract frames at start, middle and end and actually look at them: face not cut off, captions readable and clear of platform UI zones (bottom ~25%, right rail), hook banner legible, no black frames.
- Listen-check boundaries when possible: first word complete, last word complete, no clipped syllables.
- Verify credit line, title, caption and hashtags match campaign rules exactly.

## Deliverable package

Per clip, hand Liam: the MP4, plus a ready-to-post block — title (hook-first, under 60 characters), caption with source credit and original link, 3-5 hashtags (niche first, no #fyp spam), suggested posting time only when asked, and the moment's score with its one-line reason. Report honestly which signals were available (heatmap present or not) and any approximation made (for example word timing estimated from SRT).

## What this skill deliberately adds over its sources

- Hook scoring, hook banner and cold-open option (neither source had them).
- Word-by-word highlighted captions in Bahasa Indonesia inside the safe zone (source captions were bilingual sentence lines at the frame bottom).
- Vertical 9:16 reframing with a blur-canvas fallback (the chapter clipper kept landscape).
- Transcript-signal fallback ranking when no heatmap exists (the heatmap clipper depended on it).
- Frame-accurate re-encode, loudness normalization, QC frame checks, campaign-rights gate and source-credit package.
