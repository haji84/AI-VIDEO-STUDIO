# AI VIDEO STUDIO | Roadmap

Evaluation is based on verified, usable product requirements, not number of commits / PRs / AI calls.

- [x] Find source-grounded highlights from local visual and audio changes and edit the chosen scenes in Final Cut Pro. [Real Mac verification](PROJECT_STATE.md#highlight-discovery-on-the-mac-december-14)
- [x] Use Japanese purpose requests to create and compare SNS, attention-led shorts and chronological instructional edits on the Mac. [Native project and playback verification](PROJECT_STATE.md#purpose-based-editing-on-the-mac-december-14)
- [x] Start Japanese-directed editing from Finder and pass selected text via a macOS Service. [Mac entry-point checks](PROJECT_STATE.md#mac-and-chatgpt-entry-points)
- [x] Mac local editor turns Japanese directions and sampled footage into an
  editable Final Cut Pro sequence with cuts, titles and source audio.
  [Mac verification](PROJECT_STATE.md#japanese-direction-to-final-cut-pro-on-mac)

## Issue #67 — direct Google Photos intake

- [x] Reuse the existing Picker OAuth/editor path and check current official retrieval rules.
- [x] Implement bounded retry, per-item/byte progress, persistent content deduplication,
  separately stored photos and official private phone-selection link (targeted tests).
- [x] Run Mac Chrome with synthetic provider responses through edit/export/full replay/restart.
- [ ] Complete owner policy/credential consent and live Desktop OAuth on Mac.
- [ ] Verify real one-video and multiple/photo intake, repeated-selection deduplication,
  live recovery and local editing/export without Drive.
- [ ] Independently review the candidate and verify Windows and phone separately.
- [ ] Finish owner-usable operational setup; preserve Draft #51 and no-main-merge boundary.

## Current Issue #37 Gate A — 2026-11-27 JST

- [x] Reproduce main-equivalent missing ffprobe/invalid JSON failures; share tool discovery and bounded response validation.
- [x] Retain completed validation-failed transfers; explicit authenticated retry after restart without re-upload, with integrity and duplicate/stale protections.
- [x] Guard shutdown ownership and unsupported-hard-link storage targets (synthetic filesystem/process cases).
- [x] Actual Linux browser two-upload recovery → numerical first-cut review/apply → Japanese-caption/source-audio MP4 → replay/decode/restart readback. Node196/Python78 + four browser scopes passed.
- [x] Apple Silicon MacBook: tool discovery with restricted PATH, JSON error regression, canonical workspace fix, two-upload recovery without resend, numerical first-cut review/apply, captioned MP4 playback to end, full decode and restart SHA-256 readback.
- [x] MacBook Finder launch into a dedicated local workspace, standard Japanese font, normal one-video import through first-cut review and MP4 export, and restart from the same workspace. [MacBook launch verification](docs/validation/MACOS_LOCAL_EDITOR_2026-11-24.md)
- [x] Hosted offline checks, four Linux browser flows and native Windows tool-discovery fixtures passed for the tested code. [CI run](https://github.com/haji84/AI-VIDEO-STUDIO/actions/runs/45177252481)
- [x] Windows runner: real WinGet FFmpeg/ffprobe 9.0.2 discovery with a restricted PATH, Japanese JSON diagnostics and analysis with Unicode paths, two-upload recovery, reviewed first-cut, captioned export, full playback/decode and restart SHA-256 readback. [Windows verification](docs/validation/WINDOWS_MEDIA_GATE_A_2026-11-24.md)
- [x] Locate the original v2.2/v2.2.1 ZIPs on the ZBook and verify their handoff SHA-256 digests without overwriting or running the old app.
- [ ] Obtain the original exception call-site evidence and independently verify the distributed v2.x runtime repair.
- [x] On the physical ZBook, verify WinGet FFmpeg/ffprobe 9.0.2 with a restricted launch PATH and launch the editor against the owner-requested USB/exFAT SSD. [Evidence](docs/validation/ZBOOK_EXTERNAL_SSD_2026-11-25.md)
- [x] Fix native exFAT import/output publication, source restoration after rename, and Windows output integrity checks; verify synthetic MP4 playback, full decode and restart readback. [Evidence](docs/validation/ZBOOK_EXTERNAL_SSD_2026-11-25.md)
- [x] Run hosted Linux/Windows checks on the branch with the SSD fixes. [All three jobs passed on `7c0addc19`](https://github.com/haji84/AI-VIDEO-STUDIO/actions/runs/45945991589)
- [ ] Resolve the six native symlink-fixture failures on exFAT or verify the supported native suite with equivalent coverage on that filesystem.
- [x] Gate B local video transfer resumes from the last confirmed chunk after interruption and editor restart. Verify the complete file identity before sending the remaining bytes.
- [ ] Gate B: verify long video continuation on the physical exFAT SSD and complete unattended batching.
- [ ] Gate C: private separate-network phone acceptance. Gates D/E: semantics, ASR, TTS and one-hour or tens-of-GB four-device acceptance.
- [x] MacBook Google Photos panel accepts downloaded videos. Optional Photos Picker passes simulated Google selection through actual local editing, MP4 export and replay. [Verification](docs/validation/MACOS_GOOGLE_PHOTOS_2026-11-24.md)
- [x] After a user's Picker selection, automatically import and prepare a first-cut candidate on Mac. Verify a closed editor page, cancellation, project reopening and pending imports with synthetic footage. [Verification](docs/validation/MACOS_GOOGLE_PHOTOS_2026-11-24.md#選択後の自動取り込みと下書き作成)
- [x] Windows runner confirms the desktop launcher, simulated Picker selection and local file import, automatic first-cut preparation, reviewed export, complete playback and restart readback. [Verification](docs/validation/WINDOWS_GOOGLE_PHOTOS_2026-11-24.md)
- [x] Use the ZBook's Codex connection to verify launching the GitHub version, importing downloaded synthetic video and exporting to the owner-requested external SSD on the physical machine. [Evidence](docs/validation/ZBOOK_EXTERNAL_SSD_2026-11-25.md)
- [x] At the owner's request, create a dedicated Google Cloud project and enable Photos Picker API for ZBook direct import. [Setup receipt](docs/validation/GOOGLE_PHOTOS_ZBOOK_SETUP_2026-11-25.md)
- [ ] Finish the prepared Google Auth setup after owner agreement to the displayed user-data policy; create the Desktop OAuth client with action-time confirmation, configure it privately on ZBook, then verify owner-selected live Photos download to the external SSD.

Product and remote acceptance remain open. See the
[MacBook receipt](docs/validation/MACOS_MEDIA_GATE_A_2026-11-23.md) and
[prior Linux receipt](docs/validation/ZBOOK_MEDIA_GATE_A_2026-11-15.md).

## Historical checkpoint — 2026-10-29

Current checkpoint: 2026-10-29 JST / UTC. PR24 is integrated at main
`c6bbd8d6f72d2653f350d6a01f9daf1d5ab31a13`, tree `2175c9bde1a35ab6629c9d8cda95a939ee709dd5`.
[Main run40806270812](https://github.com/haji84/AI-VIDEO-STUDIO/actions/runs/40806270812)
passed both jobs: existing-editor and two-workspace source-relink return
PASS_SYNTHETIC_BROWSER; Node167/Python60 test-case executions passed with no skip.
The actual112,392-byte and42,074-byte MP4s advanced in Chrome and fully decoded;
QA hashes matched and saved history/source identities/original media were preserved.
The earlier failed and first-success runs remain in
`docs/validation/BROWSER_ACCEPTANCE_2026-10-29.md`; PR24 carries final-head/main evidence.
These synthetic results do not complete the product/platform goal.

## Current bounded requirement — saved-cut visual preview

P0 and GOAL F5/F8 already require preview/export timing and visible effects to match.
The candidate adds an explicit, read-only, maximum7-output-second saved-cut result
using the existing compositor/export profile. The material player keeps its current
source-inspection/split role. Local generated-media parity and lifecycle faults are
verified separately from actual-browser acceptance, which is pending for this new
path at candidate freeze. The carrying implementation PR and its receipts record
subsequent review, hosted exact-head acceptance and integration;
full-timeline audio/effect parity, native platforms and novice testing remain open.
Design: `docs/work/PREVIEW_PARITY_DESIGN_20261029.md`.
Evidence: `docs/validation/PREVIEW_PARITY_2026-10-29.md`.

## P0 Local-first mobile foundation

- [ ] iPhone: capability and performance test with owned footage, Japanese speech and effects.
- [ ] Portable local non-destructive project schema (sources, cameras, offsets, timeline, effect keyframes, narration, four audio buses, history).
- [ ] iPhone prototype: import -> timeline -> caption/effect -> preview -> local MP4 export -> reopen.
- [ ] Deterministic renderer: preview and exported MP4 have matching timing and visible effects.
- [ ] Four-bus audio mixing: source, narration, BGM, SE; ducking, fade, repeat and timeline persistence.
- [ ] Japanese offline voice generation with reusable file output and device performance evidence.
- [ ] Beginner UI: one-tap effects, thumbnails, clear undo/redo and recoverable state.

## P1 Multi-device / AI

- [ ] Android Media3 native adapter, benchmark parity.
- [ ] Windows and macOS desktop adapters; do not require ZBook uptime.
- [ ] 1–N camera synchronization, drift/silence handling and confidence gating.
- [ ] Per-device local ASR and light scene/pose/object analysis, real measurements.
- [ ] Content-based edit proposal and bounded independent quality checks.
- [ ] Multi-source real-world acceptance with actual GoPro/Insta360 footage when accessible, including 360-degree source constraints.

## P2 Optional cloud (future consent required)

- [ ] Opt-in private sync / CPU or GPU background job.
- [ ] Per-job cost quote, owner acceptance and safe budget gates; optional R2 storage.

## Deferred product commercialization

- [ ] Stripe, user accounts, subscription tiers and billing.
- [ ] Public commercial launch, support, rights and privacy compliance.
- [ ] GORIQ integration for development workflow only, separately authorized.

No item becomes checked merely because a design document or test stub exists.

## Current verified M1 slice (Work, updated 2026-10-29 JST)

- [x] Portable v1 project/time/source/audio/effect contract, strict reload and undo/redo; actual local disk roundtrip tested.
- [x] Streamed source hash/relink, fail-closed manifest bridge, real saved 3-camera caption/source-audio MP4 and full decode on Linux.
- [x] Fix renderer protected-file/temp/report aliases, verify source hash/capabilities at render boundary, migrate actual legacy IDs/profile.
- [x] Bind persisted four-bus timeline to FFmpeg mix; actual synthetic PCM checks timing, mute, loop, fade, ducking and delayed source audio (M2, Linux only).
- [x] Local desktop server import/edit/history/restart/reopen and real MP4 download API; preserve explicit audio/effects and reject stale edits (M3, synthetic).
- [x] Whole-output decode/frame-count check, black/silence/sample-peak evidence, output-hash/revision-bound report persistence and explicit manual re-edit -> fresh inspected MP4 (M4-A, synthetic Linux).
- [x] Per-audio timing/trim/speed/gain/loop/fade and explicit removal connected to common save/history/actual export; protect independent audio from later video auto-follow (A1, synthetic HTTP/PCM, GUI acceptance blocked).
- [x] Local sync candidates, bound evidence, explicit review/save/reopen, shared-clock camera choice and nonzero-offset camera export (S1, synthetic). Drift/real-device confirmation remains open.
- [x] Saved editor first-cut proposal from existing low-level signals; explicit source/revision-bound preview/apply, protected manual effects/four-bus audio, history/restart/re-edit/actual MP4 (P1, synthetic). Learned semantics and physical devices remain open.
- [x] Whole-output still/freeze candidates and aggregate PTS cadence evidence, warning-only explicit review/re-edit; old report coverage honest (F8-B, synthetic only).
- [x] Measured long/multiline static captions, Japanese glyph coverage or explicit failure, saved evidence/history and actual MP4 audio preservation (PR #19, synthetic Linux/Pillow 13 only).
- [x] Reference-checked true-peak measurement in the existing output QA report, with intersample-overshoot, safe/silent/unavailable/partial fixtures and honest legacy display. Global results cannot identify an edit clip. TESTED_SYNTHETIC; not a limiter or playback guarantee.
- [ ] Complete F8 device caption acceptance, intelligibility/true-peak guarantees, bounded automatic repair and real-device evidence. Limited technical checks are not full output quality acceptance.
- [x] Explicit audio-gain edit -> Undo/Redo/save/restart/reopen -> fresh MP4/true-peak report, preserving previous output/report and original input (synthetic HTTP/PCM; +2.6 -> -4.2 dBTP after -6 dB edit). Not a GUI, limiter or intelligibility guarantee.
- [x] Restore/select up to 50 recent completed output/report pairs after restart, with bound hashes, explicit missing/changed evidence refusal and stale-project navigation checks. Two actual MP4s/downloads/full decode tested; no deletion of older files. Legacy migration covers only the last completed output; GUI/device acceptance remains open.
- [x] Explicit saved-JSON source relinking in a new local workspace: match selected media bodies to saved identities across current/Undo/Redo, retain verified partial copies without editing, then explicitly Open. Same audiovisual MP4 can keep video/BGM roles; missing/wrong/stale sources refuse. Actual two-workspace edit/restart/MP4/full decode tested; its real Linux Chrome UI flow also passed run40804733070. Physical acceptance remains open.
- [x] Actual existing-editor synthetic browser acceptance on exact PR24 code head a767cc976a719cf325f0e717a3eab4d32e768b9c: import/sync/first-cut preview/apply, explicit original-audio edit, caption/trim/Undo/Redo/save/reload/BGM and MP4 playback/full decode. Run40804733070 PASS, repeated after PR24 integration on main run40806270812.
- [x] Actual saved-JSON relink synthetic browser acceptance on the same PR24 code head: three source IDs/two files, dual MP4 roles, historical BGM, wrong same-name refusal, partial-copy restart, explicit Open, history/gain/restart and MP4 playback/audio. Run40804733070 PASS; physical-device acceptance remains open.
- [ ] Novice usability, complete audio/effect controls, preview/export parity, native platforms and real-user tests.

These M1 items are TESTED_SYNTHETIC. Broader P0/platform boxes stay open.

## L0 baseline added in development (2026-10-21)

- [x] Dependency-free numerical **first-cut proposal** on 1/2/3+ synthetic cameras, tested in Node (10 cases). This is not semantic AI editing.
- [x] Genuine FFmpeg short synthetic 3-camera signal extraction -> proposal -> video export -> full decode integration test in Linux container.
- [ ] Review proposal quality against actual owned multi-camera footage and establish timing/semantic metrics.
- [ ] iPhone / Android / Windows / Mac real-device evidence from `prototypes/device-lab/DEVICE_LAB.html` and future native app; **all physical devices still pending**.


## New audio integration milestone (2026-10-21)

- [x] Four-route source/BGM/SE/narration **short browser test prototype**, verified on synthetic files in desktop Chromium; static tests 11/11 PASS and actual exported PCM frequency evidence.
- [ ] Physical iPhone Safari export with real selected source + optional owned BGM/SE; verify audio codec, output playback and audible track correctness.
- [ ] Android Chrome and desktop manual browser runs; record anonymous JSON and independent output QA.
- [ ] General full-duration / high-resolution audio exporter with frame timestamps, ducking, voice file synthesis and durable project timeline; device-native backends where needed.


## iPhone original audio export check

- [x] Implement source-only short selected-video captioned MP4 diagnostic, with no mix of extra tracks, analyzer readings and explicit user verification; desktop Chromium & FFT pass.
- [ ] Physical iPhone Safari: save a selected-source MP4 with visible caption and original audio, replay the saved file in Files, submit anonymous JSON.
- [ ] For iPhone failure, choose the smallest native iOS AVFoundation export slice instead of retrying identical browser recording without evidence.
- [ ] Expand only after success: BGM+SE mix, actual Japanese AI-voice file, full-duration and high-resolution export.


## Owner iPhone visual/audible acceptance (2026-10-21)

- [x] Owner checked the four short browser output criteria: real selected video, test caption, audible original audio and Files-app saved-MP4 playback. This is **USER-REPORTED PASS**, not independent codec validation.
- [ ] Capture anonymized JSON/codec observations for the same iPhone result, without uploading sensitive video.
- [ ] Real iPhone BGM+SE mix export and playback; verify original sound intelligibility, audio sync and saved MP4 support.
- [ ] Complete reusable timeline, long video/4K export, high-quality Japanese TTS audio file creation and native mobile backends.


## iPhone original-audio repair, latest evidence 2026-10-21

- [x] Analyze owner-provided JSON: source-only MP4/replay and visible caption pass, but original audio absent; zero source/output WebAudio meters. Earlier owner screenshot marked provisional, this detailed failed audio check takes precedence.
- [x] Prototype a bounded 96 MiB `decodeAudioData` + `AudioBufferSource` iOS compatibility path and no-success-on-silence guard. Verify on desktop Chromium using synthetic audible and deliberately silent-start MP4s.
- [ ] **Real iPhone Safari**: compatibility page source-only output contains original sound, visible source video/caption, Files-app saved playback, and nonzero source/output meters. Preserve failure if unsuccessful.
- [ ] Only then re-test local BGM/SE within memory/duration budgets; high-resolution and native mobile editing remain separate goals.


## Latest iPhone audio-buffer result (2026-10-21)

- [x] Physical iPhone iOS `DECODED_BUFFER` Web Audio source and output signal are nonzero. Owner checked original sound audible in output and saved Files replay; source/caption visible.
- [ ] Page's explicit **output MP4 replay diagnostic** still `NOT_RUN`. Retest, save JSON, verify `REPLAY_ADVANCED` and all owner flags before **user-reported browser acceptance**.
- [ ] Independent MP4 codec/PCM inspection from a non-sensitive exported file and A/V sync measurement.
- [ ] Separate iPhone BGM/SE mixing; SE over the prototype's 90-second guard currently rejected. Native/full-duration/multi-camera remain future requirements.
