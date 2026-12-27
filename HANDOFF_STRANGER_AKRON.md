# HANDOFF - Stranger Files "Akron" video (written 2026-12-27)

Read first: `CLAUDE.md`, `PROJECT_MEMORY.md`. Reply to Negin in Persian. Scripts / prompts / on-screen text in English. She works from iPhone/iPad.

## Who / what
- Negin runs two channels: **What if with Bo** (Bo brick-toy series, see handoff in the Bo notes) and **Stranger Files** (@StrangerFilesofficial, English faceless true crime). One channel per week. At most ONE question per message. Do not add to her workload.
- She does: Flow images, ElevenLabs voices, uploads, screen recordings of footage. Claude does: editing, motion graphics, thumbnails, titles/descriptions/tags, Shorts.

## Current project: "Akron" (Jason Shockley / Benjamin "Benny" King / Gary R. Ballis)
- Script = her boyfriend's own text: `research/stranger-files/akron-script-EN-v1.md` (69 paragraphs). **Never rewrite it.** Only name/fact corrections.
- Voice: `assets/stranger-files/akron/voice/lines/001..069.mp3` (her ElevenLabs).
- Footage: her muted screen recordings of a YouTuber's re-edit of ID's "The Murder Tapes S9E2 The Elder Murders" (8 parts). Proxies (960x540) are in git: `assets/stranger-files/akron/footage/partN.mp4`. **Full-quality raw recordings and the rendered masters live only in the ephemeral scratchpad** (`/tmp/claude-0/s/540689362623/scratchpad/akf/partN_raw.mov` + `b6/`, `akron_full1.mp4` 2.4 GB). If the container was reset, ask her to re-send the 8 recordings (parts 1,2,3,5,6,7,8,9) before re-rendering.
- Build: `tools/stranger/akron_build6.py` (all 69 paragraphs, one `P(...)` line each; footage cut from raw recordings with crops 662x372+187+124 (1036x720 parts) / 466x262+111+80 (parts 2, 9)), graphics engine `akron_gfx.html` + `akron_gfx.js` (Playwright/Chromium canvas -> PNG alpha). Usage: `WORK=... CLEAN=<dir with partN_raw.mov/partN_clean.mp4> B4=<dir with s1.mp4,s2.mp4> python akron_build6.py OUT.mp4 [001 002 ...|all]`; `NOFINAL=1` renders sections only (3 parallel workers = ~75 min for the full video). `FORCE=1` re-renders cached sections.
- Status: **Full draft 1 delivered** (23.5 min, 4 x 6 min 720p parts). Her reaction: first "footage can be better but build everything, we fix at the end", then (after viewing) very unhappy ("افتضاح", 3 days on one video). She will give line-by-line notes tomorrow. **Wait for her notes; do not guess.**

## Her standing rules for this video
- English version: NO subtitles on narration. Captions ONLY on clips that keep original footage sound (black-box bold captions).
- SFX: none, except the typing clicks of the "A month and a half before..." card.
- Name callout (red arrow + red bracket box beside the person) only ONCE for Sarah (when the voice says "Sarah Evans").
- Real map of Akron under map graphics (OpenStreetMap tiles, attribution on screen "MAP DATA OPENSTREETMAP CONTRIBUTORS").
- Real photos in dossier frames (Benny `img/benny.jpg`, Jason `img/jason.jpg`, Gary `img/gary.jpg`, all cropped from her footage). Jason in court `img/jason_court.png` = cleveland19.com og:image -> credit in description.
- No real crime-scene body/gore images (earlier agreement) - she once asked for a body photo; I used the bedroom shot slowed + own body-map graphic; she accepted the latest version.
- Key images held 3-4 s, professional crime-doc motion graphics, footage matched sentence-by-sentence.

## Known to-fix list (from my own review of draft 1)
1. p7 night/dark clips too dark -> brighten (curves/gamma).
2. YouTuber's own baked subtitles visible in some p2/p3/p5/p6/p9 frames.
3. Dossier stamp overlaps long names (Jason/Justin cards) -> name font size ~60.
4. Some clips start with the previous graphic for a second (p2 256 -> use 258+; always +0.3-0.5 s margin after graphics).
5. No original-sound captioned clips yet (hook, Sarah, interrogation); no outro.
6. Quality ceiling: her screen recording (~700 px card region).
7. Then: title / description / tags / thumbnail (credit the YouTuber's channel - name unverified, ask; credit cleveland19 photo and OpenStreetMap).

## Other open items
- Bo channel: EP03 "What if the Sun died?", analytics of EP01/EP02 (Windsor quota), EP02 post-upload steps.
- Stop hooks: the naksha hook always has nothing to apply -> one short line. An "untracked files" hook may fire (mp4 are gitignored; `git add -f` only specific assets).
- Copyright warning about using another YouTuber's footage was already given ONCE - do not repeat.
