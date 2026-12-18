# Attribution

`olf_viral_clipper` is an original Olympus Forge skill written for Muse,
created 2026-12-19 after Liam asked which of two public skills to apply.
No code was copied from either repository; the scripts here are new,
standard-library-only implementations.

Concepts it builds on, with thanks:

- op7418/Youtube-clipper-skill (MIT) — semantic analysis of subtitles to
  find meaningful segments, yt-dlp download plus subtitle extraction,
  FFmpeg clipping and burned-in subtitles, per-clip summary output.
- retpara645/muse-paradox (MIT), specifically the described
  `paradox_yt_viral_clipper` concept — ranking viral moments from the
  YouTube Most Replayed heatmap and timestamped comments, cutting 9:16
  clips with ffmpeg, packaged as a Muse custom skill. That repository's
  contents were not downloaded or installed; only its public description
  informed the concept, and the ranking/rendering code here is original.

Both projects are MIT licensed. If code from either is ever incorporated
directly in the future, keep their copyright and permission notices with it.
