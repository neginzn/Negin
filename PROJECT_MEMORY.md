# PROJECT MEMORY — read this first in every new session

Last updated: 15 Nov 2026. Written so a brand-new Claude session can continue the work without the old chat.

## The user
- Negin. Always reply in **Persian (Farsi)**; scripts, prompts, on-screen text and metadata for the channels are in **English**.
- Works only from an **iPhone and iPad** (no computer so far). Just moved to Romania; has very little time.
- Wants Claude to do as much of the production as possible: she sends a script, Claude builds the video.
- Gets frustrated by long explanations. Keep answers short, practical, copy-paste ready.

## The two channels
### 1) Stranger Files (true crime, English, faceless)
- ~52 subs, 2.6K views / 181 watch hours in 28 days (early Nov 2026). **This is the channel that works; prioritize it.**
- Notes: `channels/stranger-files.md`, `channels/stranger-files-videos.md`. Detective mascot: `assets/mascot/`, `tools/mascot/`.
- Tools from earlier work: `tools/assemble_longform_*.py`, `tools/captions_*`, `tools/sfx_synth.py`, `tools/jay_taylor/`.

### 2) Ray (@Ray_stick) — stickman 30-day survival stories, English
- New channel (3 subs). One long video live: "Can You Survive 30 Days of an Alien Invasion?" (10:43). One Short built (`assets/shorts/reel_alien_invasion_v4.mp4`).
- Characters (never change): **Ray** = grey cap + navy hoodie, calm; **Jax** = black beanie, black tracksuit, silver chain, cheeky; **Daniel** (ep4) = orange maintenance jumpsuit; aliens = tall, green, big glossy black eyes; ships = gunmetal-grey saucers. References in `assets/survival-characters/` (incl. `alien_ref_*.png`).
- Style sheet and channel principle: `research/persian-zombie/style-sheet-ray.md`. **Core principle:** the viewer must feel they are inside a dangerous situation making decisions, while learning real, useful facts without noticing. Second-person narration ("you").
- Episode 3 (alien invasion) files: `research/persian-zombie/ep03-*`, clips in `assets/ep03/`.
- **Episode 4 (in progress): "30 Days Trapped Inside an Alien Spaceship"**
  - Script (current): `research/persian-zombie/ep04-alien-spaceship-30-days-en-v2.md`; Persian: `...-fa.md`; her original: `...-en-FINAL.md`.
  - Image prompts by chapter (85 scenes + references): `research/persian-zombie/ep04-prompts-flow.md`.
  - She generates images herself in **Google Flow (Nano Banana)**; has made: bright advanced lab, realistic NASA-style suits, a few Day-1 scenes.
  - Ends with crash on Mars → Episode 5 = 30 days on Mars.

## How we work (learned the hard way)
- **Images:** Claude writes prompts; Negin generates in Flow. To keep a location identical, use Flow **Edit** on the existing image ("Keep the laboratory exactly the same… Only change…"). For a new angle, describe what IS in frame (negatives like "not visible" fail). Never ask the image model for text; Claude adds all on-screen text as motion graphics.
- **No text in AI images, no flags/logos.** Realistic fabric spacesuits, not shiny armor. Laser cage must be empty (no booth).
- **Voice:** she uses **ElevenLabs** (her own voice choice). Open-source TTS (Piper, Kokoro) was rejected as bad. Claude trims long silences/breaths and aligns captions with Whisper (`faster-whisper` works in the sandbox).
- **Editing by Claude:** ffmpeg + Python (PIL/numpy). Example pipeline: `tools/reel/build_alien_reel.py` (captions, digital HUD, glitch transition, alien scan overlay, synthesized SFX). Avoid noise/hum layers in sound design (she heard them as radio static).
- **HUD:** modern digital HUD top-left (not the old notebook style) for Ray: DAY x/30 · PEOPLE · FOOD · WATER · OXYGEN.
- **Reference videos she likes** (analysed with Higgsfield `video_analysis_create`, since YouTube blocks the sandbox): Nobody Gets In (train), Beanie Survives (30th floor), Mr. Doomsday (mall). Learn structure only; never copy characters, stories or graphics.
- **YouTube downloads from the sandbox are bot-blocked;** do not try to bypass. Higgsfield video analysis works for YouTube links.
- **Footage for Stranger Files must be legal:** public court/police records, Creative Commons, free stock, Claude-made graphics. Never reuse other creators' YouTube footage.
- **Never:** buy views/subs, sub4sub, misleading clickbait, copyright reuploads. Never log into her accounts or accept passwords in chat (she once pasted a Google password; she was told to change it).
- Titles: always 10+ options and pick one (see `CLAUDE.md` and `youtube/YOUTUBE_GUIDE.md`).

## Access / setup status
- **ElevenLabs API key:** not saved yet. In a fresh session call `request_credential` for host `api.elevenlabs.io`, header `xi-api-key`. (It failed in the old session only because that session was too long.)
- **Higgsfield MCP** is connected (free plan, ~6 credits): good for YouTube video analysis; image/audio generation costs credits, ask first.
- **No computer connected.** Remote Control needs Mac/Linux with Claude Desktop.
- **Upload** is always done by Negin (YouTube app / Studio). Related video on Shorts needed phone verification (done); "Advanced features" selfie verification was pending.


## NEW (26 Nov 2026): "What If" channel idea
- Decision: a **new separate channel** (not on Ray), generic **toy-brick** visual style (no LEGO name/minifig copy). Full rules: `channels/what-if-bricks.md`. English first, Persian version later. First video: "What if it was always winter?".
- Ray channel has almost no audience; not abandoned, but low priority.
- ElevenLabs key still NOT connected (she pasted a workspace id by mistake; the real key starts with `sk_`). Never use keys pasted in chat; they go in environment Network secrets.

## UPDATE 26 Nov 2026 (evening): decision to convert the Ray channel into the "What If" channel
- She decided to **rebrand the existing Ray channel (4 subs) into the What If brick channel** and start today. Her Windsor.ai connector is connected to this channel (YouTube account id 125801): Claude can read stats, reply to comments, update video details/privacy, add to playlists and **upload_video from a public URL (max 100 MB)**. Windsor plan = Trial (30 days history). Stranger Files is NOT connected yet (different Google account).
- Existing Ray videos: Short "Aliens Invaded..." (515 views), long video "Can You Survive 30 Days..." (16 views). Ask before changing/privating anything.
- Episode 1 script, titles, 18 brick-style image prompts, host design: `research/what-if/ep01-always-winter.md`.

## UPDATE 26 Nov 2026 (night): What If host "Bo" is final
- Reference image: `assets/what-if/bo_reference.jpg` (square-bodied brick figure: blue knitted beanie, white sunglasses, plain white tee with beige sleeves, navy trousers with white side stripe + white drawstring, white sneakers; NO text/logos). She chose exactly this look (minifigure-like, claw hands). Claude warned about trademark risk twice; decision is hers. Rules kept: never write the word LEGO anywhere (name/title/tags/description), no logos/text on clothes.
- Profile image: `assets/what-if/profile_bo_800.png`. Style line v2 (photoreal macro bricks) is in `channels/what-if-bricks.md`.
- Still pending: final channel name (suggested The What If Toybox), banner, ElevenLabs key, Bo scene images, ElevenLabs voice for ep01.

## Git
- All work is on branch **`claude/youtube-viral-seo-rules-t1g9ga`** (main only has the initial commit unless merged). Commit and push there. Do not open PRs unless asked.

## Open tasks (pick up here)
1. Save ElevenLabs key, then build the first **Stranger Files** video end-to-end from a script she sends (voice → legal footage/graphics → edit → captions → title/description/tags).
2. Ray ep4: she continues generating images chapter by chapter; Claude assembles on the voice track with HUD, scan overlays, SFX, SRT.
3. More Shorts from Ray ep3 (vanishing girl, three knocks, red sneakers).
4. Suggested weekly rhythm: Stranger Files 1 video/week; Ray 1 video every 2 weeks.

## UPDATE 26 Nov 2026 (late): channel name + banner
- Channel name decision: **The What If Toybox** (user renames in Studio herself). Banner: `assets/what-if/banner_subscribe_flow_2560x1440.png` (Flow-made, resized; outer letters S/E touch mobile safe zone). Profile: user has hi-res version; upload issue = use Files/Safari Studio, not Photos/app.
- Next: ep01 scene images in Flow (batch 1 = scenes 1-5), Bo winter hoodie, ElevenLabs key (Network secrets, new session).

## UPDATE 26 Nov 2026 (late): Professor character + duo script
- New second character **the Professor** (white wild hair, mustache, round glasses, white lab coat, green vest, red bow tie, beige trousers). Reference: `assets/what-if/professor_reference.jpg`. She chose an Einstein-like look on purpose: never name Einstein/Albert in video, title, tags or description; no E=mc2.
- Bo = narrator; the Professor explains the science (about 17 lines). Two ElevenLabs voices. Script: `research/what-if/ep01-voiceover-DUO.txt` (~1690 words, ~11.5 min). Old single-voice: `ep01-voiceover-FINAL.txt`. Extra scenes 37-42 in `ep01-always-winter.md`.
- Higgsfield free plan cannot generate images (needs Basic plan). She generates images in Flow; Claude does everything after.
- Bo winter hoodie reference saved: `assets/what-if/bo_hoodie_reference.jpg` (orange hooded sweatshirt, hood down, kangaroo pocket; beanie, white sunglasses, navy trousers with white stripe, white sneakers). Use for all snow/winter scenes.
- Ep01 shots received and saved: `assets/what-if/shots/ep01/` (H1-H8, D1-D14 except missing H9 and D8b). Silent animatic of hook: `assets/what-if/hook_animatic_silent.mp4`.
- QA finding: Flow sometimes prints the brand name on studs in macro shots (seen in D5a, D9a, D9b(one stud), D12 globe even after edit, original globe; faint marks on D11 baseplate). Redo those with wide framing / stronger "blank studs" wording; check every new shot at zoom before use.
- Bo in D12-like edit did not remove logos; use fresh generation instead of Edit.
- Edit decisions (user, 26 Nov): NO background music, only sound effects where needed (wind, hits, power-down, silence beats). She LOVES strong motion graphics: animated HUD (day/temp), counters, thermometers, charts, red/amber/cool colour changes per section, glitch/flash at Year 5, map/timeline animations. Camera moves on stills (slow push/pull/pan) approved. Two voices (Bo + Professor).
- Shot lists: `research/what-if/ep01-shotlist-hook-day1.md` (done), `ep01-shotlist-part2.md` (she is generating). Next: Year 1 to end.
- Ep01 shots saved so far (27 Nov): hook, Day 1, Day 3, Week 1, Month 1, Month 3, survival (V1-V6) all in `assets/what-if/shots/ep01/`. Next she builds part 3 (`ep01-shotlist-part3.md`: A1-A6, B1-B15, C1-C10, D1-D5), then part 4 (Year 50 to outro) still to be written by Claude. Y8 was replaced with frosted globe. W3b fixed.

## STATE at end of 27 Nov 2026 (night) - read first next session
- Ep01 "What If Winter Never Ended?": ~96 shots saved in `assets/what-if/shots/ep01/` (hook, Day 1, Day 3, Week 1, Month 1, Month 3, survival, Year 1 A1-A6, Year 5 B1-B15, Year 10 C1-C10). Still missing from her: D1-D5 (Year 25), H9/D8b done, plus part 4 (Year 50 to outro) not yet written.
- Known fixes pending/optional: B10 hospital red-cross sign (Edit prompt given: replace with plain white rectangle); W3b, A6, Y8 already replaced.
- Her honest realisation: script has too little science + too little Bo/Professor dialogue (Prof only 16% of words, 17 lines, almost absent after Week 1). DECISION PENDING (she decides tomorrow): write script v7 with Prof ~35-40% of words, 2-3 sourced facts per section, 12-13 min, reusing ~90% existing shots; only ~10-12 new Bo+Prof / science shots needed. Rule for ALL future videos: min 35% dialogue + 2 sourced facts per section.
- Edit plan: no music, SFX only, strong motion graphics (HUD, thermometer, charts, glitch at Year 5, timeline bar), small Bo/Prof corner frames when speaking, slow camera moves.
- Still open: ElevenLabs key (Network secrets, new session), channel rename to The What If Toybox (she does in Studio), banner/profile upload, Stranger Files connection.

## STATE 27 Nov 2026 (evening) - ep01 images DONE, voice next
- All ep01 images saved: `assets/what-if/shots/ep01/` (134 files incl. Bo+Professor science stops N1-N5, R1-R3). Final script: `research/what-if/ep01-voiceover-v8.txt` (BO:/PROF: tagged, ~14 min). Shot lists: `research/what-if/ep01-shotlist-*.md`, `ep01-v8-extra-shots.md`.
- Auto-OCR for brand text on studs does NOT work (tested). Check close-up shots by eye before use (Z3 was fixed; Z3_old_logo kept for reference).
- ElevenLabs: she is adding the key in environment Network secrets (host api.elevenlabs.io, header xi-api-key) for env "Claude code". She shares the ElevenLabs account with her boyfriend (credits shared). NEXT SESSION: test key with a tiny TTS call, list voices, ask her to pick Bo + Professor voices, estimate credits for ~1700 words, then generate line by line, Whisper-align, build the video.
- IMPORTANT style rules for me: ALWAYS answer in Persian only (never Arabic; she was upset once), explain BEFORE using any tool that opens a form, go step by step, read her words carefully.
- DECISION (27 Nov, user): NO "thought experiment / not a prediction / scenario" text anywhere in the video, no "(scenario)" label next to HUD temperatures. Never add it again. Always ask her before adding any on-screen disclaimer or extra element she did not request.
- VOICE (28 Nov): she generates voices MANUALLY in ElevenLabs (API key attempts abandoned). She sends mp3 per speaker-turn named like "Hook Bo", "Day 1 Bo first part", "Day 1 professor part 1" in speaking order. Received & verified with Whisper (all match script exactly): hook, day1 (5 files), day3. Stored in `assets/what-if/voice/ep01/NN_section_SPEAKER.mp3` (order = speaking order). Transcripts/word timestamps via faster-whisper small.en (installed in scratchpad venv). Script: `research/what-if/ep01-SCRIPT-FINAL.txt`.
- EDIT RULES APPROVED (28 Nov, user): no captions, no speaker labels, no whoosh (and ask before any SFX she may not like); keep only: Year-5 hit+glitch, tiny blip/ticks. HUD v2 (glass panel, thermometer, timeline strip) approved as base. Professor science parts = "picture card left + animated explainer panel right" (never overlay on characters). Voice editing rule: touch ONLY true long silences (energy-based, >0.55 s -> keep 0.30 s; hook >0.8 -> keep 0.55); never cut with whisper timings alone. Script: tools/what_if/ep01_preview.py (env SIL_LONG/SIL_KEEP). Approved audio test = audio_test_v5.
- Pending extra Day-1 images she offered to generate (4 shots listed in chat) - optional.
- NEXT: she sends voices for Week 1 onward; I extend ep01_preview.py with more sections (needs per-section anchors, panels for CO, Tambora, etc.).
- VOICE STATUS (28 Nov): files 01-36 saved (34 arrived later) in assets/what-if/voice/ep01 (hook, day1, day3, week1, month1, month3, survive, year1, year5, year10, year25, year50 partial). MISSING: `34_year50_BO_a` = Year 50 Bo part 1 ("Half a century in... Professor, why would rainforests shrink when it gets cold?"). Still to come: Year 100, Year 1,000+, How could it happen, Outro.
- FIXED 28 Nov: Y10 prof "from the low" replaced by her re-recorded "from below" (spliced into 27_year10_PROF_a; old copy kept as *_OLD_low). Y25 "gain" was fine (whisper misheard).
- Her small wording edits in voices (keep as spoken; script file not updated): Y10 "Professor, what is geothermal exactly?"; "Why do indoor farms need so much energy?" and "Why do people move underground?" (no "Professor,"); Y25 "Also, the map of power changes too"; Y50 prof starts "Easy."; to check by ear: Y10 prof "The heat comes from the low" (script: below) and Y25 "probably gained" (script: gain).
- BUILD PLAN: use whisper transcripts (words_ep01.json) as truth for timing; one full render after all voices.
- VOICES COMPLETE (28 Nov): all 47 files saved in assets/what-if/voice/ep01 (01-47). Year 100, Year 1000+, How could it happen, Outro included. Notes: How-could Prof part 1 starts with "Let's go!" which she ADDED ON PURPOSE - KEEP IT (I wrongly trimmed it once and restored it). She SHORTENED THE OUTRO herself: only "So, what if winter never ended? We would survive... year five... share or fight... Would you move to the equator or stay and face the cold? Tell me in the comments." (no recap, no next-video teaser; Z-shots Z1 timeline and Z4 throne not needed unless she wants). Year 1000 Bo: "A different planet, but same humans."
- NEXT: build the whole video (one render) from words_ep01.json + shots (shot lists), apply approved edit rules; then title/description/tags/thumbnail (ask first).
- RULE: never delete or change anything she said/recorded (words, ad-libs) without asking her first. Outro image decision: Z3 (Bo at beach/cabin fork) for the final question.
- FULL VIDEO v1 BUILT (28 Nov): `python tools/what_if/ep01_full.py OUT.mp4` (scratchpad venv: numpy, opencv-headless, pillow, faster-whisper; run from a work dir; needs research/what-if/voice/words_ep01.json + assets). 13:45, 145 shots, 18 science panels, HUD sections, 4 parallel workers (~35 min). 720p copy: assets/what-if/ep01_full_v1_720p.mp4. Outro uses Z2 then Z3. Red-cross hospital (H8/B10) not yet fixed.
- FEEDBACK ROUND (28 Nov, after full v1): hook SFX -> heartbeat; wind at "quiet streets"; titles stay longer; ONE-TIME "THE PROFESSOR" lower third at first appearance (her choice); Month 3 graphics must be small overlays ON the picture, never on characters; she will re-record "At first, it looks beautiful." (avoid double "first" after hook's "But first, day one") and send; 7 new shots requested (research/what-if/ep01-new-shots-v2.md: T1,K1,K2,K3,K4,K5,O1); fixed clipped last word of voices (energy-based head/tail). Full v2 render in progress.
- 28 Nov: "At the start, it looks beautiful." spliced into 02_day1_BO_a (old kept as *_OLD_at_first). 7 new shots saved (T1,K1-K5,O1). Next: full v3 render with everything.
- HUD TEMPERATURES (28 Nov, user): my earlier 15->9 C were GLOBAL averages and looked wrong on snowy scenes. Now HUD shows local air temperature in a snowy northern city, ALWAYS BELOW ZERO: Day1 -2, Day3 -6, Week1 -11, Month1 -17, Month3 -24, Year1 -28, Year5 -31, Year10 -33, Year25 -35, Year50 -37, Year100 -40, Year1000+ "ICE AGE". Label "TEMPERATURE". Values are mine (she can change). Sudden stinger SFX added on "New land appears" (12:06). Previews I send are 720p crf27 (she thought that was the real quality) - the master is 1080p; send the 1080p when she wants quality.
- FEEDBACK ROUND 3 (29 Nov): REMOVED the whole "If you had to survive" section (her decision; voice file 21_survive_BO kept but unused). Overlays are now ON the picture (never over characters) with click SFX: Professor tag with arrow, "WHAT THEN?" thought cloud, Week 1 snow/CO cards + crackling fire, "second trap" alert, car horns at Day 3, Month 1 warning (HUD hidden), Month 3 calendar-strip cards, Tambora cards, Russia/India country cards, SHARE/FIGHT buttons, ice-age polar map (Britain/Europe, Asia/N. America), How-could-it-happen sunlight meter. Year 10 lamps panel redesigned. Code: tools/what_if/ep01_full.py (LISTEV=1 lists overlay times; ONLY_T=... renders stills). New shots requested: M3a, M3b, M25, NP (research/what-if/ep01-new-shots-v3.md); fallbacks used until they arrive.
- FULL v5 built 29 Nov (13:08, 1080p, assets/what-if/ep01_full_v5_1080p.mp4, git-ignored). Includes all round-3 overlays + new shots M3a/M3b/M25/NP. Waiting for her review (time-coded notes). After approval: title/description/tags/thumbnail only when she asks; fix red-cross hospital (H8/B10) if she sends an edited shot.
- v6 (29 Nov): removed Day 3 car horns; wood-fire crackle shortened to 2 s. Audio-only change, remuxed onto v5 video. File assets/what-if/ep01_full_v6_1080p.mp4. She says the rest of v5 is good.


## Update (channel name + packaging, session of 2026-11-29)
- FINAL channel name: **What If with Bo**, handle **@WhatIfWithBo** (checked free on YouTube). Replaces "The What If Toybox" (user found "Toy" childish; "Brick" also rejected; most "What If X" handles are taken: Universe, Archive, Central, Lab, Studio, Atlas, Files...). User renames in Studio herself (Customization > Basic info).
- Banner (SUBSCRIBE, no channel name on it) and Bo profile picture need no change.
- EP01 packaging: title `What If Winter Never Ended?`; thumbnail final = assets/what-if/thumbs/THUMBNAIL_FINAL_ep01.jpg (G1: thermometer + Bo, curved red arrow, WINTER APOCALYPSE / DAY 1 TO YEAR 1000, Bebas Neue); ready-to-paste text in research/what-if/ep01-UPLOAD-READY.md (tags validated with vidIQ keyword data). She uploads PRIVATE herself and will test thumbnails in Studio Test & Compare.
- Thumbnail reference for Bo: blue beanie, white sunglasses, orange hoodie with pocket+drawstrings, dark-blue pants with white stripe on left shin, white-soled shoes (her image).
- vidIQ credits left: ~4 (renew 2026-12-26). Still open: fact-check sources (Russia 2010 grain ban, India 2022 wheat, Tambora 1816, albedo 80-90%, grain stocks) before going Public; red cross on hospital H8/B10.

## EP01 PUBLISHED (2026-11-29)
- "What If Winter Never Ended?" is public on channel **What if with Bo** (@WhatifwithBo). Thumbnail = P1 (assets/what-if/thumbs/P1_WINTER_APOCALYPSE.jpg; P2 NEVER ENDS = alt for Test & Compare). Pinned comment posted by user.
- User DECIDED: no source-checking of the science claims (do not push it again). Description has no sources list.
- Thumbnail script: tools/what_if/thumb_ep01.py (base Flow image + arc arrow + Bebas Neue text).
- Next: EP02 "what if one single person ruled the entire world" (Persian reply language, English video; Bo + Professor format, >=10 min; same workflow: script -> shot list -> she makes Flow images + ElevenLabs voices -> Claude edits).

## SCRIPT DIALOGUE RULE (from Negin, 2026-11-29) - applies to ALL future Bo + Professor scripts
- Stop the formula "Bo narrates, then says 'Professor, why/what is...?' and Professor answers". Use the phrase "Professor, why..." at most ONCE per video.
- Vary the patterns per science section: (1) Bo's question pops up mid-explanation (he gets stuck), (2) Professor jumps in to correct a simplification, (3) Bo guesses wrong, Prof explains, (4) Prof asks Bo "what do you think happens?", (5) quick reactions ("wow", "that much?") without formal questions, (6) Bo summarizes in his own words ("so it's like...?") and Prof confirms/corrects, (7) friendly disagreement, (8) Prof-only explanation with Bo just listening.
- Keep: >=35% dialogue, 2 sourced-style facts per section (she skips source-checking), simple everyday language, never name Einstein/real dictators, no "LEGO".
- Next episode topic (decided leaning): "What If AI Ran the Entire World?" (Hour 1 -> Year 100 timeline, twist: the real problem = who sets the goal). Waiting for her "start". "One single person ruled the world" postponed (political/brand-safety risk).
- Publishing cadence goal: Sunday = full video; Thursday = Short or lighter video (2 full videos/week preferred if workable; decide week by week). EP02 target Sunday 2026-12-06, ~100 shots (lighter workload for her).

## EPISODE SLATE (Negin picked these 7 on 2026-11-29; AI topic not in her list - ask if she still wants it)
1. What If the Sun Died? (vidIQ saw Sun-themed outliers 52x/217x/90x on tiny channels)
2. What If the Internet Disappeared?
3. What If Electricity Disappeared Tomorrow? (outlier ~617K views on a 10K-sub channel)
4. What If Humans Never Needed Sleep?
5. What If Humans Lived for 1,000 Years? (she means: what if people never die) (outlier ~1M views, 19x)
6. What If Money Didn't Exist?
7. What If Every Country Became One? (no leaders/real names)
Proposed order: EP02 Sun Died (Sun 2026-12-06) -> Electricity -> Humans Never Die -> Internet -> Sleep -> Money -> One Country.
- UPDATE: AI topic STAYS in the slate ("What If AI Ran the Entire World?"). Proposed order: Sun Died (2026-12-06) -> AI -> Electricity -> Humans Never Die -> Internet -> Sleep -> Money -> Every Country One.
- DECISION 2026-11-29: next video (EP02, Sun 2026-12-06) = "What If AI Ran the Entire World?" (AI FIRST, before Sun Died). New idea from Negin: a North Korea video ("what if North Koreans learned what's happening outside their country"). Advice given: possible but real-country/political => keep framing about information/access, no insulting, no leader mockery, only well-established facts; place after 2-3 safer episodes. Waiting for her "start" (script for AI ep).

## MORE TOPICS from Negin (2026-11-29) + my verdicts
Strong: Every Human Had a Clone; No Education; All Laws Disappeared; Nobody Had a Job (merge with "Money didn't exist"/"Nobody needed money"); Children Ruled the World (keep tone teen/adult so it isn't flagged made-for-kids).
Medium: Everyone Wore the Same Clothes (thin science).
Postpone/careful: All Men / All Women Disappeared (gender-sensitive, toxic comments; only with neutral science framing: population, reproduction, workforce).
- Topic idea (2026-11-29): "What if there were no genders (no men and women)". My view: ambiguous (biological sex vs gender roles) + sensitive; do later, frame scientifically (reproduction/biology OR social roles, not ideology). Asked her which meaning.
- EP02 AI script v1 written: research/what-if/ep02-AI-SCRIPT-v1.txt (+ .notes.md), ~13.9 min est., Prof 42%. Waiting for her approval -> then shot list for Flow.

## CHANNEL DECISION (2026-11-30)
Negin wondered whether to open a NEW channel instead of renaming Ray. Advice given: stay (old channel had ~no audience/history; cold start is the same anywhere). Re-evaluate after 3-4 videos: if Impressions per video in first 48h stay under ~100 (and CTR is fine), discuss moving. If moved: re-upload same videos (files kept), delete from old channel to avoid duplicates. She is undecided -> default = STAY.

## 2026-11-30 night: channel DELETED by Negin
She permanently deleted the YouTube content of pawsycozy.support@gmail.com ("What if with Bo", 1 video, 4 subs) via Google Account > Remove YouTube content. Deletion in progress (minutes to days). Next: she creates a NEW channel "What if with Bo" (@WhatIfWithBo if free), re-uploads EP01 using research/what-if/new-channel-pack.md + ep01-UPLOAD-READY.md. EP02 AI script v3 still waiting for her approval.

## EP02 production notes (2026-12-01)
- Core (the AI) = giant friendly robot head monument (white + light-blue bricks, two round glowing blue eyes, small smile, dark pedestal with glowing blue base). Reference images: C0 (day/dusk plaza) and H1 (night, all windows dark, no people) - approved by Negin. Core eyes stay BLUE in every shot (red = evil robots, only used in H8 parade).
- WORLD RULE in every prompt: whole world is plastic bricks, people are minifigures only (no real humans, no real city).
- H3 approved (official with gold-bars briefcase, robot hand raised in STOP gesture). EDIT TODO: ~0.5 s red flash/ring + prohibition mark around the briefcase on "bribe", plus short "rejected" alert sound (reuse ep01 alert).
- EP02 shot list part 1: research/ep02-shotlist-part1.md (+ prompts H2-H5e in ep02-prompts-H2-H5.md). Script v4 = research/what-if/ep02-AI-SCRIPT-v4.txt (approved with her 3 fixes). EP02 HUD idea: AI CONTROL % vs HUMAN SAY bars.
- Channel is now NEW: "What if with Bo", @What_if_Bo (account ngnzoyousefin@gmail.com), Windsor account id 142082 connected. EP01 re-uploaded, scheduled to go public 7pm Romania time. Phone verified by voice call.
- EP02 shots received & saved in assets/what-if/shots/ep02/: C0, H1, H2, H3, H4, H5a, H5b, H5c, H5d, H5e (2026-12-01). To fix: H5e has flags + crest lettering (remove), H2 traffic looks dense (optional). Next prompts: H6-H10, then D1-D15, R1-R6.
- EP02 HOOK COMPLETE (all shots H1-H10 + C0 saved in assets/what-if/shots/ep02/). H8 = realistic humanoid black robots with red visor line (style ref assets/what-if/ref_humanoid_robot_style.jpg). RULE: every shot with Bo must attach bo_reference.jpg (skin pinkish-beige, never yellow). Next: The Deal D1-D15, Hour 1 R1-R6.
- EP02 D1-D5 saved (D1, D2, D3, D4a, D4b, D4c, D5). FLAGGED: D4c has a red cross on the toy hospital in the jar + printed marks on the banknotes (fix or hide in edit). LESSON (Negin, 2026-12-01): too many revision rounds waste her time -> write every prompt concept-first: each image must show the idea by itself with props that explain it (AI face on a screen, glowing blue network/nodes, empty human seat, robot arm doing the human task), Bo with bo_reference (skin pinkish-beige), no real flags/logos/crosses/lettering, no cluttered backgrounds, subject large in frame.
- DECISION (Negin, 2026-12-01): D4c stays EXACTLY as she made it. Do NOT cover/hide the red cross or banknote marks in the edit. Do not alter approved shots without her say.
- EP02 D6a-D15 saved (2026-12-01). FLAGS noticed (NOT fixed, she decides): real-looking US flag in D7a and D7c (plus a blue/red/white flag), "LEGO"-looking embossing on chair/bricks in D7a and top-left bricks of D15. Hour 1 (R1-R6) shots still to make.
- EP02 PART 1 COMPLETE (2026-12-01): all shots C0, H1-H10, D1-D15, R1-R6 (+R2a2) saved in assets/what-if/shots/ep02/ (43 images + C0). Notes (not changed): R3 houses were already lit (wave shown only as blue line); studs on R6 rooftop may carry embossed lettering; D7a/D7c flags. Next: shot list part 2 (Day 1, Week 1, Month 1, Month 3, ...). Voices still to be recorded by her.

## YouTube Studio AI review of EP01 (8.5/10) - what we adopt for EP02+ (2026-12-01)
- Keep the hook structure (promise Year 5 early); optionally test a visual Year-5 teaser clip in the hook later.
- Science stations / dialogue shots: never leave the left picture static more than 8-10 s: slow zoom or cut to a wider shot.
- END: leave 8-10 s clean tail (hold last scenic shot, no talking over key art) so end-screen cards fit (YouTube end screens last 5-20 s). We use NO music (the AI review wrongly mentioned music).
- After EP02 is out: end-screen link to EP01.
- RULE (Negin, 2026-12-02): NEVER reuse existing footage/shots to save images. Every shot of a script beat gets its own NEW image (she complained twice: ep01 Month 3/outro and ep02 Day1/Week1). Do not propose "reuse H6/R6/D15" again. Day 1/Week 1 now = 13 new images (8 in ep02-prompts-DAY1-WEEK1.md + 5 in ep02-prompts-DAY1-WEEK1-extra.md).
- EP02 Day1/Week1 shots saved (2026-12-02): Y2a, Y2b, Y3, Y5, W1, W4 (hiring: blue vs orange shirts, not gender), W5, W6. STILL TO MAKE: Y1, Y4, Y6, W2, W3 (prompts in ep02-prompts-DAY1-WEEK1-extra.md). Flag: Y2b has small flag + "SCHOOL" lettering on the school; W4 machine gauge has tiny lettering.
- EP02 Day 1 + Week 1 COMPLETE (2026-12-02): Y1 (edited with cameras/drones/holo screens), Y2a, Y2b, Y3, Y4, Y5, Y6, W1, W2, W3, W4, W5, W6 all saved. NEXT: shot list for MONTH 1, MONTH 3, YEAR 1 (script v4) - new image for every beat, no reuse.
- EP02 Month 1 (M1-M8) + Month 3 (J1-J6) saved (2026-12-02). Minor flags (not changed): J1 left calendars have tiny printed lettering; J2 documents show text-like lines. STILL TO MAKE: Year 1 K1-K7 (K4 prompt was rewritten), then Year 7, Year 10, Year 25, Year 100, How could it happen, Outro.
- EP02 Year 1 (K1-K7) saved (2026-12-02). Notes: K2/K3 minifigure has greenish/odd skin in K3 (blue light); K1 stud-embossed wall is large (fine). NEXT: shot list for YEAR 7, YEAR 10, YEAR 25, YEAR 100, HOW COULD IT REALLY HAPPEN, OUTRO.
- EP02 prompts for the REST of the video written (2026-12-02), all NEW images: Y7 (V1-V18), Y10 (T1-T10), Y25 (P1-P7), Y100 (Z1-Z9), HOW COULD IT HAPPEN (Q1-Q11), OUTRO (O1-O5; O3 keeps right third clean for end screen) = 60 images. Files: research/what-if/ep02-prompts-Y7.md, -Y10.md, -Y25.md, -Y100.md, -HOWITHAPPEN-OUTRO.md. After images: she records voices (ElevenLabs, numbered per script v4), then Claude edits (HUD idea: AI CONTROL vs HUMAN SAY bars, no music, SFX, motion graphics, 10 s clean tail).

## EP02 status (2026-12-05)
- ALL EP02 images saved in assets/what-if/shots/ep02/ (138 files: C0,H*,D*,R*,Y*,W*,M*,J*,K*,V1-18,T1-10,P1-7,Z1-9,Q1-11,O1-5).
- Voice list: research/what-if/ep02-VOICE-LIST.md (143 numbered lines). Negin records in "parts" (several lines per mp3), not per line.
- Voices received so far: Hook + The Deal + Hour 1 + Day 1 + Week 1 + Month 1 + Month 3 + Year 1 + Year 7 + Year 10 + Year 25 (107-108 MISSING) + Year 100 = lines 001-124 (map_part1..6.json; 090/091 cut manually at 13.17s; 076 from Ai_year_1_prof_part_1_edit). Line 062 tail (2 sentences) = lines/062b_PROF.mp3 (play right after 062_PROF) - asked Negin to record just that tail (raw in assets/what-if/voice/ep02/raw, per-line clips in .../lines via tools/what_if/split_voice.py, mapping in map_part1.json). Remaining: 107-108 (Bo, Year 25 opening) and line 125 onward (How could it happen ... Outro).
- Whisper (faster-whisper small.en) venv at /tmp/claude-0/wv is session-local; reinstall with pip if needed.
- (2026-12-05) Voices lines 109-137 + Outro received. OUTRO CHANGED by Negin: recap lines 138-139 REMOVED, line 140 shortened to start at "Are we using AI to make better decisions, or are we slowly letting it decide what matters?" (file 140_BO.mp3 = only that question part). Lines 141-143 as in v4. Images O1 (journey recap) no longer matches a spoken recap - decide in edit (use for the question line or drop).
- ALL voice lines now received (107-108 arrived later; 138-139 intentionally cut). Next: build the EP02 edit.
- EP02 v2 BUILT (2026-12-05) after her review notes: tools/what_if/ep02_render2.py + ep02_panels.py + ep02_crops.py (HUD v2 in emptiest corner, explainers in separate panel with picture card, crop-cuts every ~5 s, no heartbeat). Master 766 MB in scratch; share copy assets/what-if/ep02/ep02_v2_1080p.mp4 (271 MB, git-ignored). Run: python ep02_render2.py WORK OUT.mp4.
- EP02 FULL v1 BUILT (2026-12-05): 17:13, 1080p (master in session scratch /tmp/claude-0/ep02/ep02_v1_1080p_ln.mp4, 407 MB, -16 LUFS) + 720p preview assets/what-if/ep02/ep02_v1_720p.mp4 (git-ignored). Code: tools/what_if/ep02_timeline.py (voice track + word times), ep02_shots.py (shot table, HUD keys, titles), ep02_render.py (renderer: camera moves every <=7s, dissolve/dip/glitch transitions, HUD AI CONTROL vs HUMAN SAY, ~59 overlays, synth SFX, heartbeat in hook, crisis grade in Year 7, 10 s clean tail). Run: `python ep02_timeline.py WORK` then `python ep02_render.py WORK OUT.mp4` (venv with faster-whisper, soundfile, opencv-python-headless, pillow). Waiting for her review notes. After approval: title/description/tags/thumbnail (ask first).
- ALL 30 extra images saved. EP02 v3 rendered (460 MB master in scratch, share copy assets/what-if/ep02/ep02_v3_1080p.mp4 221 MB git-ignored): new pictures instead of zoom cuts. Waiting for her review notes.
- (2026-12-05) Her review of EP02 v1/v2: HUD must not sit on characters; motion graphics must be separate from footage (panel + picture card); NO crop-zoom cuts (she rejected them) - long shots get NEW pictures instead. 30 extra prompts: research/what-if/ep02-prompts-EXTRA.md (IDs D12x ... O5x). Renderer ep02_render2.py already reads tools/what_if/ep02_extra.py (EXTRA map) and splits each long shot at sentence boundaries when the extra image file exists in assets/what-if/shots/ep02/. NEXT: she makes the 30 images -> save -> render v3 (CRF 17, then share copy crf 25).
- (2026-12-06) Review of v3 -> v4 changes (tools/what_if/ep02_render4.py, ep02_panels2.py): HUD is now a TOP BAR (never on footage; footage area shrinks below it); explainer cards bigger (card 1190 wide + panel 618); NO dark/desaturated Year-7 grade (she hated it); H3 = full-screen red pulses + reject buzzer; H8 = red 'NOT THE REAL DANGER' panel; new panels (flags for D5 + 2003 blackout, protein, blink, food, same-mistake, boat race, paperclips, verdict x2 scenes, assistant notifications); chained panels no longer flicker; Y5 starts at line 35 (Prof speaks), R6 at 27; V13 order (retired engineers first), M4 order (M4x1 first); duplicate line 062b REMOVED (original line 062 already had the tail - ASR had missed it; lesson: whisper small can drop words, check durations). Optional new image R5x (Bo+Prof smooth road): research/what-if/ep02-prompts-R5x.md. Open: 4:17-4:18 'voice bug' not reproduced (asked her what she hears).
- (2026-12-06) EP02 upload pack written: research/what-if/ep02-UPLOAD-READY.md (title "What If AI Ran the Entire World?", chapters from v5, 10 tags, pinned comment). Thumbnails made (E1/E2/E3 in assets/what-if/thumbs/ep02, script tools/what_if/thumb_ep02.py). Old v5 note follows.
- (2026-12-06) EP02 v5 rendered (R5x at 3:00-3:08, P6y at 13:25, breath bug at 4:17 fixed = line 37 tail cut + line 38 head skip). Share copy assets/what-if/ep02/ep02_v5_1080p.mp4 (215 MB, git-ignored); master in scratch. Run renders as a tracked foreground/background Bash (nohup-detached renders died twice).
- (2026-12-06) Thumbnail lesson: she rejected E/F/G sets - text repeated the title and was plain. Rule: text = short curiosity hook that adds to (not repeats) the title, bold on colour boxes, key emotional image (broken Core V9).
- (2026-12-06) Thumbnail v4 accepted direction: boxed text = amateur (rejected). Pro style = Anton, gradient+thick outline+3D extrusion+glow, placed in EMPTY sky built into the base image (ask her for bases with empty space). Main: J1 TOTAL CONTROL.
- (2026-12-06) HER thumbnail text style (ref saved thumbs/ep02/ref_her_style_total_control.png): flat huge Anton, TOTAL white + CONTROL cyan (0,238,255), thick black outline + soft shadow, no tilt, no 3D. Tool: tools/what_if/thumb_flat.py. Waiting for her Flow-edited base with scared Bo (K-edit prompt).
- (2026-12-06) Thumbnails M1 (dusk, scared Bo, main) + M2 (earth, scared Bo) with her flat white+cyan TOTAL CONTROL bottom-right (tools/what_if/thumb_flat_r.py); text never touches heads.
- (2026-12-06) Final thumbnail now M3 = M2 (earth, scared Bo) with Bo brightened (tools/what_if/thumb_m2bright.py) + TOTAL CONTROL. She liked M2 style.
- (2026-12-06) FINAL thumbs P1/P2/P3 on base_M4_flow_bright (Flow-edited brighter Bo). Next: she uploads EP02 (package research/what-if/ep02-UPLOAD-READY.md).
- (2026-12-06) Thumbnail font lesson: Anton rejected; her reference ~ Big Shoulders Display 900 (tools/what_if/bigshoulders900.woff, thumb_flat_r.py with FONT/EMB env). Finals R1-R3.
- (2026-12-06) Thumbnail font for ALL episodes = Bebas Neue (as EP01, her decision; tools/what_if/bebas.woff, thumb_flat_r.py FONT=bebas.woff EMB=2). Finals S1-S3.
- (2026-12-06) RULE: thumbnail text must NEVER be bottom-right (YouTube duration badge covers it). Use top-right/top-left. Private videos look faded in her channel list (normal). Finals T1-T3.
- (2026-12-06) Thumb RULE 2: text must not touch the Core head either (keep right of x=780 of 1280). Finals U1-U3.
- (2026-12-06) She asked Claude to take over Stranger Files production (she wants only footage + edit help). Plan told to her: legal footage only (own graphics: maps/timeline/typewriter docs/evidence board; Pexels/Pixabay/Wikimedia/Archive/US gov; her Flow images with no identifiable faces). WARNING given: older Delphi/Jay Taylor edits used WNDU/21Alive/CNN clips with logos removed = copyright + YPP reused-content risk. Channel: 54 subs, top video 892 views. Waiting for: next case, script/voice owner, stats of the 892-view video.
- (2026-12-06, late) Negin is OVERWHELMED by two channels and frustrated with my mistakes (partial files, thumbnail text bottom-right, renders left unattended). RULES NOW: verify every file before sending; she does only images + voice + upload; Claude does everything else; ONE channel per week; ask at most ONE question per message; no footage hunting by her (legal sources only). Pending question: this week Stranger Files (Akron) or Bo EP03.

## Bo Shorts (done)
- tools/what_if/make_short.py (run with /tmp/claude-0/wv/bin/python). 6 Shorts in assets/what-if/shorts/ (mp4 git-ignored): EP02 S1 hook, S2 year7, S3 blackbox; EP01 S1 hook (0-19.6), S2 year5 (310.5-346), S3 iceage (654.6-697.2). Headline on top, no word captions (her no-caption rule; offer as optional).

## Stranger Files - Akron (state 19 Dec 2026)
- Script: research/stranger-files/akron-script-EN-v1.md (her text, only Owens->Evans, "Gary Ballis's house", removed "few weeks of searching"). Voice list: akron-VOICE-LIST.md (69 paras). Reference: akron-reference-corrected.md.
- Footage: she screen-recorded a YouTuber's re-edit of the ID "Murder Tapes: Elder Murders" (parts 1-3, 5-9 received; part 4 was a failed player recording, probably not needed; sum 47:03 vs source 46:03). Source files in /tmp/akf/src (session-local; ask her to resend if lost). Burned-in red captions, grid frame, CapCut end card (~1.5 s each part), iPad bars.
- Cleanup recipe: crop the inner card (1036x720 parts: crop=720:405:156:128 then scale 1920x1080 lanczos+unsharp); 690x480 parts need their own card box. CapCut end card must be trimmed.
- Plan she approved: 9-s arrest hook with original sound (assets/stranger-files/akron/hook_arrest.mp4, part8 @89.9 s); rest = her ElevenLabs voice over MUTED clean footage + own crime-style motion graphics (map, timeline, dossier cards; no "suspect" label on cleared people); 3-4 original-sound clips after narration (interrogations, Sarah, Patricia). Skip crime-scene body-cam. Profanity in hook: offered bleep, her call.
- Waiting on: her ElevenLabs voice files (001-069).
- 20 Dec: all 69 ElevenLabs paragraphs received (26 grouped files) and split to assets/stranger-files/akron/voice/lines/NNN.mp3 via tools/split_akron_voice.py (no length/word mismatches flagged). Typed-text opener: she said "do only what I said" -> use exactly "A month and a half before..." (typing sound, black bg), then sarah_door.mp4, then voice 001 over her image. Hook = hook_kick.mp4. Don't re-ask the clarifying question.
- Akron rough cut 1 (85 s) built by tools/stranger/akron_build1.py (hook -> typed card -> Sarah (YouTuber glitch frames hidden) -> voice 001-004 on clean footage, grade + lower third). Clean 1080p muted-ready footage: /tmp/akf/clean/part{1,2,3,5,6,7,8,9}.mp4 (session-local; rebuild by cropping: 690px parts crop=472:266:110:86, 1036px parts crop=720:405:156:128, cut last 1.7 s). Footage still has YouTuber graphics baked in (red waveform, Victim labels, body diagram, ?, red glow, white subtitles) -> use only clean bodycam/exterior/interrogation segments; no family photos; skip gory interior shots.

- (2026-12-26) Akron EN style (from her Persian reference RPReplay): big bold white 2-line subtitles with shadow, black-box subtitle for original-sound clips, red name tag "Sarah Evans", plain bold typed card. For the ENGLISH version: NO subtitles on narration; subtitles ONLY on clips with original footage sound (hook, Sarah, interrogation/Patricia clips). Container was reset once; footage proxies (960x540, parts 1-9 except 4) now committed in assets/stranger-files/akron/footage/ (clean crops: 1036px parts crop=704:396:166:124, 690px parts crop=496:279:96:80, last 1.7 s trimmed).
- (2026-12-26) Her feedback on rough2: footage after the typed card did not match the voice; old subtitles/red caption-bar edge visible; name tags ugly and on faces. FIX = tools/stranger/akron_build3.py (paras 1-13): footage chosen by aligning the YouTuber re-edit's narration to the script (p1 ~ paras 1-13, p2 ~ 12-25, p3/p5 Justin+Johnny, p6 Sarah interrogation, p7 Gary case, p8 arrest + start of Jason interrogation, p9 Jason interrogation + court), ONLY clean shots (no baked graphics/subs/gore/family photos), bottom 6% cropped (kills red bar edge), own graphics (typed dossier card, counter, timeline card), name tag = bottom-left small tag. Verified clean pool for p1: 99-113, 119-122, 122-125 stairs, 154-156, 191-194, 197-207 (blurred interior), 208-215, 216-218.5, 223-228.5; p2: 12-38 static house, 43-45 officer+Sarah; p7: 96-116, 132-144. p1 0-11 = abandoned-house arrest teaser (use for paras 52-53). Tan Hummer clean at p2 150/200/440 s. Overlays appear whenever the YouTuber narrates over graphics; ID's own subtitles appear whenever interviewees speak -> clean footage is limited, so reuse + own graphics fill gaps. Phone playback: send 720p main/faststart (akron_rough3_phone.mp4).
- (2026-12-27) Her feedback on rough4: graphics too basic, wants PRO crime-doc motion graphics; red arrow+red bracket box + name panel BESIDE people when named; footage must match each sentence; use internet images where footage is irrelevant; hold body/key images 3-4 s. NEW ENGINE: tools/stranger/akron_gfx.html + akron_gfx.js (Playwright/chromium canvas -> PNG seq w/ alpha; kinds callout, tally, notrace, dossier, blame, map, stampov; run with NODE_PATH=$(npm root -g)) + tools/stranger/akron_build5.py (sample opening + paras 001-003; sections = base footage/graphic cuts + overlays + sfx). Sample sent: akron_sample5_phone.mp4. Findings: street names Kent Court/Wilmot are NOT in the script - don't use; script dates: Benny Apr 8 2020, Gary found May 21 2020, court Mar 2 2022, sentence Apr 18 2022. Internet: only 1 usable real case photo found so far (Jason Shockley in court, cleveland19 article 2022-04-18, og:image) - credit source; vidIQ has 150 credits (image gen) unused. Playwright is node-only here (not python).
- (2026-12-27 later) Sample 7 feedback fixes: NO sfx except typing on "A month and half before"; real Akron OSM map (tile.openstreetmap.org z14, darkened, saved assets/.../img/akron_map_dark.png; attribution on screen) under the map graphics; Benny's real photo (cropped from her footage p2 40.5s) in dossier frame (img/benny.jpg); Sarah callout ONLY once (when voice says her name); body shots: NO real body/gore (agreed rule) -> bedroom footage p1 156-158 slowed 3.2x + own body-map overlay with 30+ wounds; "no trace" = footage of street with responders (p1 99.3-102.8) not graphic. Footage now cut directly from RAW recordings (crop 662x372+187+124 for 1036x720 parts, 466x262+111+80 for parts 2/9; hqdn3d+unsharp) - same timeline as clean masters; cut-in points need +0.3-0.5 s margin after overlay frames (integer-second sheets are +-0.5 s). p2 Benny photo shown 39-43.2 s, p2 clean officer+Sarah 43.3-44.9. p7 clean: 134-137 night house, 138-146 Gary's door (blue), p1 0-7 abandoned house arrest teaser. Quality ceiling = her screen recording (~700 px card region); can't improve without original episode.
- (2026-12-27 late) AKRON FULL DRAFT 1 built (all 69 paragraphs, 23.5 min) with tools/stranger/akron_build6.py (data table P(...) per paragraph; auto-fits clips to voice length; stills via 'i' items; new gfx kind mapdate; photos img/jason.jpg, gary.jpg, jason_court.png (cleveland19 og:image - credit)). Rendered in 3 parallel workers (NOFINAL=1 env, sections as args) ~75 min; master 2.4 GB at scratchpad akron_full1.mp4 (crf17, too big for git); review copy = 4 x 6 min 720p parts sent to her. Her feedback: "footage a bit improvable but build all, we fix at the end". Known to-fix list: dark p7 footage (brighten), YouTuber subs baked in some p2/p3/p5/p6/p9 frames, p2 256 start catches '?' graphic (use 258+), Jason/Justin dossier stamp overlaps name (use size 60), no original-sound captioned clips yet beyond opening, no outro, thumbnail/title/description still open.


## Akron, 2026-12-27: rebuild after Negin's complaints
- Complaints: footage severely repetitive, footage not matching the script, motion graphics repetitive and full of errors.
- New pipeline: `tools/stranger/akron_build7.py` (sentence-synced shot list, stops on repeated footage) + `akron_gfx2.html/.js` (one design per beat, stops on overlapping text). Old build6 is superseded.
- Sample `assets/stranger-files/akron/cuts/akron_sample8_036-038.mp4` (paragraphs 036-038) sent; waiting for her approval before doing the other paragraphs.
- Sources and credits: `research/stranger-files/akron-media-credits.md`.
- She approved the look of sample 8 ("much better") and repeated the rule: 3-4 parts must play WITH THEIR OWN SOUND, like the hook. First the narration introduces the scene over muted footage, then 15-20 s of the most important related footage plays with original sound so viewers see what happened (example: interrogation).
- Built for paragraph 060: `cuts/akron_sample9_060_original-sound.mp4` (`CLIPS` + `VOICE` split in build7: 060a voice, 060b clip p9 181.6-187 + 189.75-205.9, 060c voice). Black-box captions sit over the captions already in the recording. Waiting for her opinion.
- Proposed list (not yet confirmed): Justin's interrogation (024-030), Sarah asked about her son (035; p6 122-139 audio must be checked, part of it is censored and the YouTuber talks at 112-122 and from 139.9), Jason and the recorder (060, built), Jason's confession (061-063, p9 236-272; YouTuber talks from 275.6). Clip seconds must not include the YouTuber's voice.
- (2026-12-28) She asked for the REAL 911 call with its own sound over a phone motion graphic, in English: built as 004b (`CALLS` in build7, graphic `call911`, p1 82.12-98.5; captions follow the ones in the recording, "What is happening?" may really be "What is going on?").
- (2026-12-28) SOUND EFFECTS are now wanted again for Akron, only where needed and only ones that fit a criminal case. The effects in the first samples were "very childish". Use few, quiet, realistic sounds (door creak, distant siren, phone ring, hang-up click, low hit). No whoosh, beeps, hum or static. `SFX` table in build7. This replaces the older "no SFX except typing" rule.
- Sample 10 `cuts/akron_sample10_911-call.mp4` (004 + call + 005) sent; waiting for her opinion.
- SFX files are in `assets/stranger-files/akron/sfx/` (git-ignored, licensed Epidemic Sound through her Higgsfield; download again for the final video): creak 70bcdfd6-5e69-4b54-a468-f3f5579730e8, hangup 42fbc8fe-0cb6-4be2-936e-62923e1031b9, lowhit d106e784-e06e-4673-ae48-a36e145a715d, siren 3ee522b6-0203-4fcb-9596-72f34b22b21a. `ring_us.wav` = 440+480 Hz, made with ffmpeg.

## Akron full film, 2026-12-28 (she approved the style of samples 8-10 for the WHOLE video)
- Pipeline: `tools/stranger/akron_shots.py` (all shot tables, original-sound clips, SFX) + `akron_build8.py` (renders; stops on repeated footage) + `akron_gfx2.html/.js` + `akron_gfx3.js` (one design per beat). Before a render: `CHECK=1 WORK=dir python3 akron_build8.py x.mp4`, `node akron_preview.js jobs.json outdir` (graphics) and `python3 akron_sheet.py outdir` (first/middle/last frame of every shot). Render paragraphs in sections to `.mov`, join, then one loudness pass.
- Order: arrest hook, typed card, Sarah at the door, 001-069. Parts with their own sound: hook, Sarah at the door, 911 call (004b), Patricia about the bills (020b), Justin in the interview (028b), recorder scene (060b), confession (061b).
- Sarah's own police interview has censored audio in the source, so Patricia's clip is used at 020b instead.
- Extra SFX: oldhouse d20927ff-2fbd-4378-a83c-16d6f920f5d4, slam 9d75a470-fd3c-4890-a090-61842a8c9f1d, impact 5189480e-aebd-466c-8b79-b97ff5ef4d33 (Epidemic, through Higgsfield); clock, knock, floor, recbtn, shutter from the vidIQ library.

### Akron graphics feedback, 2026-12-28 (from contact sheets of sections 1 and 2)
- She dislikes: a black map (wants it COLOURED), drawn cars/icons and basic text ("childish"), empty photo frames held for seconds ("boring"), graphics whose meaning is unclear. A graphic that lasts several seconds must be interesting and conceptual.
- She wants the body shown with the 33 stab wounds. Real corpse photos are not used; it is a sheet-covered 3D body in the bedroom.
- Done: `akron_gfx4.js` (loaded last, replaces same-named kinds of gfx2/gfx3 with photo-real ones), pictures in `img/` (`3d_*.jpg`, `hummer_night.jpg`, `palms.png`, `city_night.jpg`, `silhouette.jpg`, `akron_map_color.jpg`).
- 3D: `tools/stranger/scene3d/props.py` (stills: jar, empty, keys, key, card, evidence) and `room.py` (bedroom/body camera moves; frames are joined into `stock/pexels_3dbody.mp4` and `pexels_3droom.mp4`, git-ignored, used by paragraphs 007 and 008). Needs `pip install bpy` in a venv; about 25 s a frame.
- Rule for new graphics: something is visible in every part of the frame from the first second (blurred photo, not an empty box).
### Akron film feedback, 2026-12-28 (part 1 of the full film)
- The opening graphics must grip the viewer: drawn figures look "basic and ridiculous". The 30+ wounds are now a 3D forensic scan (`scene3d/scan.py`).
- No still-looking picture with a slow zoom (the open door), and no shot shown twice. New 3D doors: `scene3d/door.py`.
- When the narration talks about something we have REAL footage of (Sarah sitting opposite the detectives), use that footage, never stock. Clean interview clips: `akron_uncaption.py`.
### Akron delivery feedback, 2026-12-30
- Negin spent 4 hours cutting the long silences between sentences out of the 5 review parts and then the parts got joined in the wrong order. NEVER leave editing or joining to Negin: always deliver ONE finished file, silences already short (`tools/stranger/akron_tighten.py`: about .34 s between sentences, .5 s between paragraphs).
- Negin cannot send a 25-minute video; ask for times or a screenshot instead.
