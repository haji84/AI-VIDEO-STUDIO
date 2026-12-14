# AI VIDEO STUDIO | Project State

Updated: 2026-12-14 JST
Product identity: independent repository, not GORIQ.
Version label: v0.3.1 design and prototype.
Production release: **NO**.
Public video-editing product deployment: **NO**. A static, public GitHub Pages **device diagnostic page only** is deployed from the separate `gh-pages` branch; no source-media upload is implemented.
Subscription / billing: deferred.

## Editing without a material number, December 14

The owner wants to refer to a registered video naturally from ChatGPT. The currently published tool asks for a number when more than one video is registered. The first usable result is a request with the number omitted that reaches Final Cut Pro and selects the intended real video. The existing private queue, 24-hour retention and Mac receiver are sufficient. The initial working estimate before the code change was not recorded. At 11:59 JST the remaining estimate is 3–10 minutes for the private release, receipt and native timeline verification, contingent on deployment and the receiver polling normally.

At 12:01 JST private version 6, source `427cefc17da16bd1c34968d9ef0de0020409d9c4`, passed its SQLite queue regression and archive validation. A fresh authenticated client discovered that only start and end seconds were required. With two real videos registered, a trim sent with only those two fields reused the previously edited video. The Mac's own scheduled receiver reported done and Final Cut Pro imported one new project 42 seconds after submission. The source file identity, 0–4 s range, 96 timeline frames, original gain and Apple DTD validated. AVPlayer played a preview to 4.00/4.00 s. XML SHA256 `c4d184f5fcbd1b8a4fb339d9bcda77080598d1adda74806a33e02e74c388efa0`. Regression checks also covered general instructions, explicit selection, replay, ambiguous and expired history, and changed catalogs. Physical iPhone input for this release was not measured. No further owner action, deployment retry or paid service was required. Aggregate token usage is unavailable.

## Highlight discovery on the Mac, December 14
07:35 JST initial estimate. Owner wants to find interesting moments throughout registered footage for the existing Final Cut editing flow. First usable artifact: a grounded highlight sequence from real source, including a moment between the previous seven sample points, with source audio. Reuse local signal analysis, frame interpretation, private tool and installed runtime. Signal extraction and focused fixtures (15–35 min, worker) can run in parallel with direction/planner integration (10–25 min, lead). Installation, comparative native and playback verification plus independent review depend on both (8–30 min, moderate confidence; source decode speed on this Mac determines elapsed time). No paid services or publication of private footage. Generic audience enjoyment requires separate audience feedback.

07:45 JST. Targeted fixtures located quiet visual changes, a rise in audio against a static picture and a late event after the previous sample points. Constant signals produced only contextual samples. On the registered 5,305.7-second recording a first comparison ranked tied peaks too early. Revised scoring and time coverage yielded six measured candidate events and a comparison scene across the source. Whole-source scan ran for 57.6 seconds, measuring 5,308 visual frames (largest sample gap 1.033 seconds) and audio at 0.5-second intervals. The local vision model compares pictures before, at and after each candidate. Source scanning and interpretation use existing tools and weights. Explicit source trims retain their original path.

The initial private-tool request produced a new 3-cut native timeline with original audio. Independent review found natural count and caption wording that could evade the highlight eligibility rule. The installed candidate `dcaebc65e29cf77e9d3c2e5608ceb993745a6a96` handles those combinations and uses measured evidence for native markers. On this candidate 161 JavaScript tests passed with 11 skips and all 12 affected Python tests passed. The final private tool request is checking the natural three-scene wording against the installed app, with native library and playback verification pending.

07:47 JST. The final release received the owner's private ChatGPT tool request using natural Japanese counting. The background Mac receiver reported done in 90.6 seconds including polling. Final Cut Pro 12.3 imported a new native project with three four-second AV cuts, original gain and measured-change timeline markers. Independent artifact review matched the exact center of all three cuts to the full scan candidates. The nearest previous sample was over one minute away in each case. Apple's FCPXML 1.10 DTD validation, native library check, 288-frame H.264/AAC preview decode and Apple AVPlayer playback to 12.00/12.00 seconds passed. Release XML SHA256 `ea55157f7147889c088670d23cae796fb895ea2e0c0ddef984569bb1896bf8c8`, preview SHA256 `9d9adc6a1302efd65f29027f3bff0d2ddcc5ca1cf5fa0f72a4a5cbfdeb191224`. Full-resolution sources, previews, candidate panels and timings are private on the Mac. Audience ratings, spoken-word meaning and a physical iPhone submission of this feature remain unmeasured.

Time from 07:35 start to first native highlight edit approximately 9 minutes, final verified slice approximately 12 minutes. Four corrections addressed temporal bias, custom directions and evidence eligibility, natural counts, and a speculative model description in markers. No further owner directions, added services or billed model calls. Aggregate lead and child usage counts unavailable.

## Purpose-based editing on the Mac, December 14
03:47 JST initial estimate for this owner request. Reuse the installed local editor, private ChatGPT queue and registered footage. First deliver distinct source-grounded SNS, attention-focused short and instructional timelines while preserving explicit instructions. Allow 15–40 minutes for rules and focused tests, in parallel with official-source research and verification preparation (5–15 minutes), then 10–30 minutes for installation, comparison on the same real footage and review, depending on local model latency. Initial confidence moderate. Existing unrelated device gates retain their status.

03:54 JST. First real social and reach projects appeared at 03:52. Regression found a declined effect could mute source sound. Source-grounded shot matching now compares the intended role with visual observations without a preferred evenly spaced frame. Local rules are derived from [TikTok Creative Codes](https://ads.tiktok.com/business/en-US/creative-codes), the [YouTube Shorts creator interview](https://blog.youtube/creator-and-artist-stories/youtube-shorts-deep-dive/), and [Columbia CTL instructional video design](https://ctl.columbia.edu/resources-and-technology/teaching-with-technology/diy-video/effective-videos/). Durations are editable local defaults. Installed Mac candidate `230e5b7` passes 158 checks with 11 skips. Re-run social and reach on the installed candidate, receive the authenticated lesson request and inspect all three native projects and playable outputs. No phone interaction required to exercise the connected tool.

03:57 JST. Installed signed build `230e5b729bfcfc35aaa9755a03cf7c7b5373022f` created three distinct native Final Cut Pro 12.3 projects from the same registered recording. Every cut carries a role marker. All reference the original media and native audio at original gain. Apple’s FCPXML 1.10 DTD validation, native library project presence and complete video/audio decoding passed. The instructional edit used the existing private ChatGPT tool, receiver and Mac, returning a confirmed new receipt. The physical iPhone was not re-tested for this addition. Social and reach used the installed Mac editor. Private viewing copies reconstructed from the native cuts were played with Apple AVPlayer to within one frame of the end. This feature encodes editorial guidance, and audience or learning outcomes were not measured.

| Purpose | Cut durations (seconds) | Preview frames at 24 fps | XML SHA256 |
|---|---|---|---|
| Social | 3, 6, 3 | 288 | `2e4304e15e94b35e7bdb7391a14a226d931187ccd62d3d7649ecf641d2f64828` |
| Reach | 1.5, 2, 2, 2.5 | 192 | `09e6a0dc7262daaca9634fbc2784fcb7b6ee7e79d6c341603cceb4bbdad0d740` |
| Instructional | 4, 8, 8, 4 | 576 | `6bdc740669c98616aafc0bfb369640ed10d3eba7619067b0f4ecf47b8ddb03b3` |

The four instructional intervals are chronological and disjoint. Native project creation through the local entry took 14.1 and 19.5 seconds for social and reach. The private instructional receipt was observed within 50 seconds, including queue polling. Reused the registered video, two installed models and existing owner-private plugin. No additional billing or owner action. Two corrections after the first working projects addressed audio negation and undue preference for evenly spaced sample IDs. Aggregate model tokens across agents unavailable. Access-controlled evidence, previews and hash receipts stay on the Mac.

03:58 JST independent review verified the installed code against the pinned commit, three native projects and output digests, role markers, original audio, chronological educational cuts and actual playback logs. First pair of native outputs in approximately 5 minutes, three default profiles reviewed in approximately 11 minutes from the recorded 03:47 start. The wider product retains its existing gates.

04:00 JST. The independent reviewer then reproduced a chronology override in instructional briefs that requested preservation of step order or placed a title at the start. The corrected, installed code is `6c4e7d322c0748148ab8765283307345e40d52ef`. The full affected suite again passed 158 tests with 11 skips. On this build a fresh private ChatGPT request combining both phrasings returned done. The new Apple-DTD-valid Final Cut library project had four chronological, non-overlapping 6-second AV cuts, a single basic title containing the requested text on cut one, and original audio on all four. XML SHA256 `0164e2c96006bbebd3401b82a8062b62aaa2b7721cca711e57f197a8e20245d1`. The three default comparison artifacts above retain their original revision and hashes. Approximately 13 minutes from the 03:47 entry to final corrected runtime acceptance. This third correction was prompted by independent review.

## New iPhone edit after a failed request

00:55 JST, December 14. The owner requests repair of the second mobile
submission and verification of one new phone message through native editing.
Initial estimate 8–20 minutes plus physical device access. First reproduce
the refusal on the deployed code and correct request identity, then verify the
Japanese brief, preserve delivery replay safety, publish owner-private and
follow one post-release phone receipt through the real Mac project.

00:58 JST: owner-only Site release
`a01e958ce1594c4531d97452f763da11cb483922` deployed successfully.
Reusing the old caller-supplied key reproduced the previous failed receipt
without enqueueing. A conflict in a paraphrased direction could also reject
the same key. The historical invocation payload was not recorded. New
manifests omit that key and recognize individual transport deliveries.
Reasons for refusing a request are logged as fixed codes, with no prompt
text, and returned to the caller. Fresh calls, transport replay, failed-key
reuse, stale catalogs, authorization and leases were tested. The Mac accepts
the phone's explicit 0–4 s / original gain / no additional sound wording;
installed revision `c2eda7c`. The authenticated metadata read passed.
The paired iPhone could not connect through iPhone Mirroring. The owner was
asked to send one message on the physical phone; watch for a new queue ID
after 00:58 JST and the matching local and native project receipts.
No write was submitted by the verifier.

01:02 JST: the owner's physical iPhone message created one fresh receipt
on v3. Mac acknowledged it and Final Cut Pro created a new 4-second project.
Inspection detected a real mismatch: source in-point 42390/24 s instead of
0, even though the correct material and linked source audio were present.
No verifier edit was submitted. Corrected Mac revision `ecdec46` enforces
explicit source ranges independently of the language model's shot choice.
The signed installed app cold-started, and its 143 passing / 11 skipped tests
include rejection of an interior source frame for a specified opening cut.
Await the next physical phone receipt to verify its frame range on the Mac.

01:07 JST: the next phone submission received a new queue ID, and the Mac
rejected the edit before producing XML. The standalone range was still being
sent through a language model for an ordinary one-cut trim. Published the
additive owner-private Site version `e9d5e8c1aead916024f6c02dd318a78fd3560cd1`
and installed the corresponding native editor and receiver at `f2adc0c`.
A dedicated tool carries the source number, start and end seconds as numbers.
The queue erases the timing data with the direction on completion. Legacy
queued edits remain readable. For plain ranges, Mac tests with actual media
and an unavailable model verify precise cuts and original gain. Confirm the
new tool once using a separate verifier ID before asking for a phone send.

01:10 JST. Fresh authenticated client discovered the published structured
trim tool and created a distinct verification receipt. Actual installed Mac
receiver and Final Cut Pro created exactly one project for material 1 with
source in-point 0, duration 96/24 s, source gain 0 dB, no additional tracks.
Apple DTD validation and real-source AV decoding passed. The v4 suite has
144 passes, 11 skips, zero failures. The separate physical phone check uses a
fresh receipt, and the verifier ID is excluded from that check.

01:12 JST: owner-private Site revision
`3ada55a32e0d2fbef11b10671365f2ba28a95fc9` aligns the upper time bound
with the native 4-hour project limit. An independent reviewer verified the
earlier 0–4 s artifact and distinguished the authenticated verifier job
from the outstanding physical phone job. No extra paid service.

## iPhone submission follow-up

00:43 JST. A second authenticated request for material 1 appeared after the
owner reported sending the phone message. Both the Site and the Mac recorded
failure, with no new native project. Initial recovery estimate 5–15 minutes
for diagnosis, correction, receiver retry and native validation. Preserve the
first receipt and confirm the actual source start, sound and native project.

**Receipt and actual recovery, December 14.** Owner reported sending from
iPhone. The matching new receipt was accepted at 00:42:24 JST and failed on
the Mac by 00:42:51, before any model chat call or FCPXML output. The older
receiver discarded both the reason and the finished instruction, so the
historical error and the plugin's exact paraphrase cannot be recovered.
The planner treated the demonstrated Japanese opening-trim phrasing as a scene
request; the installed correction at `424825f` now resolves the unambiguous
example to one exact cut at source time zero. Added local failure categories
without recording prompt text. The repaired acceptance was a distinct
authenticated request submitted from this session with the suggested wording.
The background Mac receiver reported done and produced one native library
project. Explicit source 1, starting frame 0, all 96 frames at 24 fps,
original sound, DTD validation and real Final Cut Pro playback were verified.
A local matching H.264 MP4 decoded end to end with stereo audio (−26.5 dB peak).
Physical phone ingress and corrected native delivery have independent receipts;
a second physical phone send was not required of the owner or observed.
Pinned artifacts and receipts are in the private evidence directory. Mac
regression passed 142 with 11 skips in 13.57s. First recovery at 00:47 JST,
native playback verification at approximately 00:50. No paid service used.
Full token count unavailable. Historical product milestones below describe
their state at their recorded times.

## Owner-private ChatGPT and iPhone editing requests

December 14, 00:22 JST. Owner authorized a private plugin that temporarily
holds the instruction, material numbers and request status. Local video and
models stay on the Mac. Initial estimate 20–45 minutes for the private queue,
Mac receiver and end-to-end checks, subject to native account connection and
iPhone availability. Verify signed-in owner access, background delivery,
repeated delivery, actual native edit and phone entry independently.

**December 14, 00:35 JST: private plugin installed and connected.** The
private Site runs revision `a307713a0174fc035180e2c1e9514d0faf32e32c`;
the installed Mac receiver and editor use
`57294d9851e4ba73b399fbdd03dafe47ccfd99a3`. A fresh authenticated native
plugin client discovered all three tools, read the two current material
numbers, and submitted a four-second opening from material 1 with original
sound. The logged-in Mac LaunchAgent picked it up, produced a new Final Cut
project, and reported done. The live queue no longer contained the direction.
Apple's DTD, source video/audio decoding and the actual native timeline passed.
The viewer entered playback and the playhead advanced. A separate half-second
edit used only material 2; duplicate delivery produced one project. SHA256 of
the remote edit XML: `8882e8bb4a9e96d78ee69c1e50a26b934df42019dbb6f13694473ad1abeca8ac`.
Receipts, site repository and the build archive stay in the private evidence
directory. Final Cut library projects are non-destructive. Receiver polling
is every 30 seconds while the Mac is awake and the owner logged in.

Independent review caught empty and large catalog handling and old list
selection; the corrected publication passes the queue tests including asset
100 and changed fingerprints. Mac runs 141 passed, 11 skipped, 0 failed.
Time to deployed plugin plus real Mac playback about 13 minutes after
implementation admission, excluding earlier discovery/consent. Aggregate
tokens unavailable; one owner cloud authorization, no added paid service.
The Mac lists a paired physical iPhone. Its ChatGPT conversation has not
been observed; the remaining signal is the first actual iPhone chat receipt. Ordinary-chat automatic plugin selection and
any account-level action confirmation remain to be verified on that client.
Only Mac-registered assets can be referenced. Queue entries expire after
24 hours; terminal reports clear edit text immediately.

## Mac and ChatGPT entry points

Owner requests operation outside Codex. Initial estimate at 00:07 JST on
December 14 was 12–25 minutes. Lead owns Finder cold launch and selected-text
handoff (6–12 minutes), then Mac runtime acceptance (6–13 minutes).
One independent reviewer admitted. Reuse the installed local models, video
workspace and reversible native timeline. Test cold launch, selected Japanese
text and an actual Final Cut project with zero added spend.

**MacBook acceptance passed on source `dbfda9b60fa26c78806c9e98f62fabaccbcbca42`.**
The signed user application and Finder desktop shortcut are installed. With the
previous editor stopped, the app started its packaged editor, loaded the same
local video workspace, and opened the Japanese direction field in Safari.
The macOS selected-text service accepted a Japanese instruction. Safari
displayed the exact text before submission. The real edit produced a new
native Final Cut Pro project: one 4-second opening clip, 96 frames at 24 fps,
requested editable title and muted source. The XML passed the installed Apple
DTD and the project appeared in the native library. A cold machine reboot
and the native ChatGPT app's own menu were not observed. The Mac UI tool
does not permit control of that app. The installed integration uses the
standard macOS Services menu or manual paste, with one local execution click.

Independent source review passed after correcting older editor detection,
the packaged audio dependency and bytecode writes. Full Mac editor regression
had 135 passes, 11 skips, zero failures. Private receipts include hashes of
the launcher and generated XML. Approximate elapsed time to live acceptance
was 10 minutes. No new owner inputs or charges. Total tokens unavailable.

## Japanese direction to Final Cut Pro on Mac

Initial estimate on 2026-12-13 at 23:40 JST: 20–40 minutes elapsed. The
lead owns local sampled-frame inspection, constrained Japanese planning and
the UI (10–25 minutes), followed by actual model, native project and media
acceptance (10–15 minutes). Existing Qwen vision weights, Ollama and Final
Cut Pro are installed. Memory admission is zero additional agents. Accept
a composition grounded in the registered videos, editable cuts, captions and
source audio, different results for different directions, actionable failure
and a real local playback/export. Owner intervention and spend target zero.

**MacBook live acceptance, 2026-12-14 JST.** Candidate
`caf5ceb1957e6db97c00ad830ec7576750ccc053` passed four real Chrome editing
requests on the existing Google Photos workspace. An open-ended teaser
produced three distinct shots in six seconds. A two-scene direction produced
two distinct source ranges in six seconds. A three-part brief produced three
three-second cuts, the specified native Japanese title only on the opening,
and source audio throughout. A fourth direction produced a four-second silent
opening shot with a different editable title. The existing editor project
stayed at revision 3. Final Cut Pro 12.3 opened the three-part sequence, and
its native export decoded all 216 frames with non-silent stereo audio
(peak −13.7 dB). The four XML files passed Apple's installed DTD. Hashes and
Mac verification receipts are held in the private evidence directory.

Mac editor suite: 135 passed, 11 skipped, zero failed. Briefs and sampled
frames were processed using two preinstalled local models. Up to 24 sampled
frames across 1–24 sources inform each edit. Scene identification is
approximate, particularly for brief events between samples. The supported
operations are cuts, static titles, and linked source sound or mute. Spoken
word search, transcription, extra soundtracks and speed effects are outside
this path. Open briefs get a short running time based on pace. Model probes
exposed duration, mute, trim and duplicate-selection errors, corrected before
final acceptance. First working native cut at about 10 minutes, final real
acceptance about 20 minutes elapsed. Additional owner prompts and spend were
zero. Aggregate tokens and a separate source reviewer were unavailable;
independent output verification used Final Cut Pro, the DTD and FFmpeg.

## Mac Final Cut Pro automation

Owner requested usable automation in the installed Final Cut Pro. Reuse the local
editor, registered media and saved edit. Build an editable rough cut directly
from imported videos and transfer the saved cuts, captions and linked audio.
Use a dedicated local library and linked original media. First acceptance is
a real two-source import, native timeline playback, and editable saved captions.
Initial estimate 15–35 minutes for implementation and Mac verification, assuming
the installed app accepts FCPXML without additional setup. Resource preflight
admits zero children. The lead owns implementation and runtime verification.

**MacBook acceptance passed** on source `fb4819a8cc3e13a6cb954e5ba9f5d5af36029336`.
Both buttons opened editable projects in Final Cut Pro 12.3. Two real Google
Photos videos produced a 177-frame rough cut at 30 fps. The saved edit opened
with a separate editable Japanese title and source audio. Both projects played
to their last frame. The native 6.000-second ProRes export contained 144 video
frames at 960×540 and non-silent stereo PCM. FFmpeg decoded the entire export.
Both project XMLs passed the installed Apple DTD. Mac editor regression had
131 passes, 11 skips and zero failures. Transfer supports normal-speed single
picture cuts, static titles and matched source audio. Independent music,
retiming, nonzero source timecode and split-screen transfer are unsupported.

Owner interactions and additional cost were zero. Runtime acceptance took
about eight minutes from work start. The metadata checks and test report were
recorded locally by 23:00 JST. A fixture ID needed one correction. Token totals
were unavailable. Apple import and FFmpeg provided independent runtime checks.
A separate human or agent source review is pending on the draft PR. Artifact
hashes, media sizes and regression output are in the private Mac evidence store.

## Issue #67 — Google Photos direct intake (2026-12-13 JST)

**MacBook live single-video import, edit, export and playback passed.** The
owner completed Google's official Picker. The app saved one full-size video
directly to its local workspace, displayed it in Chrome, and preserved its
source hash through editing. A six-second captioned edit exported with source
audio. Whole-file decode and end-to-end browser playback passed. The local
evidence directory records exact input/output hashes and duration.

Live intake ran on the source from `4815119a1d79305e414c055f049082b5bec49ab3`.
The first two attempts had no media bytes before retry; the third succeeded.
The first Mac transfer fix used `86e9325bbf7d6a95888b08684fa28912e20e901d`.
A controlled 310-second TLS delay reproduced the earlier fetch header timeout
and verified the new bounded HTTPS media transfer keeps the same request alive.
Mac regression with the launcher's Python and media tools: 128 passed, 11
platform skips. The Chrome fixture passed. The restored real edit/export
remained playable after the patched launcher restarted. Auto first-cut analysis
supports sources up to 20 minutes; this longer source was edited on the timeline.
Google Auth is in Testing with one owner and a local desktop credential (0600).

**Mac live multi-select and repeat passed on the delegated official Safari
Picker.** One short video and one photo were imported and decoded locally. A
repeat exposed a second JPEG rendition of the same apparent photo. The new
store records Google's persistent photo ID and verifies the saved file hash.
On the corrected path both items were counted as duplicates, with zero new
files or project revisions. The earlier test rendition is archived privately.
Runtime fix `0ce0c3011202544272a4eeb831cd8fd3c5b31124`; 129 tests passed,
11 platform skips, Chrome fixture export/decode and restart passed.
Physical Windows and phone verification remain open. No connected iPhone or
identifiable connected ZBook was available to this Mac session. Independent
review is pending resource admission.
Private media, identifying filenames and access credentials stay outside Git.
Private measurements and receipts: sibling `AI-VIDEO-STUDIO-macOS-evidence/2026-12-13/issue67`.

## Local video upload continuation (2026-11-27 JST)

**TESTED_SYNTHETIC on MacBook Chrome.** After interrupting a 16 MiB + 4 KiB
fixture and reopening the editor, the original file sent only the last 4 KiB.
The saved SHA-256 matched the selected MP4 and its browser preview opened.
A second file with the same name, size and first 16 MiB was rejected because its
tail differed. The local code path passed independent review. Long real media,
physical exFAT, unattended batching and separate-network devices still need acceptance.

## Hosted Windows launcher and media checks (2026-11-27 JST)

**TESTED_SYNTHETIC.** The Windows runner verified cmd startup, its Japanese
workspace, native browser dispatch and cleanup on Draft #51 source `7c0addc19`.
The Linux browser and offline smoke jobs also passed. The separate physical
ZBook and Mac evidence below remains the basis for device-level observations.
Live Photos, off-network phones, long real media and the product DoD remain open.
[Hosted verification](https://github.com/haji84/AI-VIDEO-STUDIO/actions/runs/45945991589)

## ZBook Google Photos authentication setup (2026-11-25 JST)

**IMPLEMENTING; live import NOT_RUN.** At the owner's request, a dedicated Google
Cloud project was created and its Photos Picker API enabled. Google Auth setup is
prepared for `AI VIDEO STUDIO` in testing mode, using the owner's existing account
for support/contact. The final user-data-policy agreement awaits the owner's
action-time confirmation. Desktop OAuth credentials, local configuration, account
consent and an owner-selected video download are not yet complete. No billing
upgrade, credential reuse, private-media transfer or public deployment occurred.
Media remains targeted to the external SSD.
[Configuration progress and exact remaining steps](docs/validation/GOOGLE_PHOTOS_ZBOOK_SETUP_2026-11-25.md)

## Physical ZBook with an external SSD (2026-11-25 JST)

**TESTED_SYNTHETIC on the physical ZBook.** Source `4253284038f2e49aeb4c8061b8459f97fe610235`
in Draft #51 fixes exFAT import, no-clobber MP4 publication, source restoration after
file-identity changes, and Windows output revalidation despite unchanged timestamps.
The owner requested external storage. The connected USB/exFAT SSD holds the everyday
workspace, synthetic fixtures, temporary media and exports. A desktop shortcut opens
the editor with that storage target.

Chrome verified two retained uploads without resending, reviewed first cut, Japanese
captions and original-audio MP4, full playback/decode and restart SHA readback. A
simulated Google Picker flow and saved-project/media recovery also passed. Python 28
passed. The complete native editor suite reported 102 passed, 11 skipped and 6 failures
while creating unsupported symlink fixtures on exFAT; this is not an all-green suite.
The targeted storage and output-integrity regressions passed. The hosted
validation recorded on 2026-11-27 followed this physical run.

The original v2.2/v2.2.1 archives are now found and match the handoff digests, but the
old runtime's exact exception call site and repair acceptance remain unverified.
Live Photos OAuth, off-network phones, large media/performance and product DoD remain open.
[Physical ZBook evidence](docs/validation/ZBOOK_EXTERNAL_SSD_2026-11-25.md)

## Google Photos on Windows and ZBook (2026-11-24 JST)

**TESTED_SYNTHETIC on Windows Server 2025. Physical ZBook verification is pending.**
`start-windows.cmd` opens the local editor and finds an installed Desktop OAuth
configuration. Windows Chrome confirmed local video selection and a simulated
Photos Picker selection through automatic draft preparation, reviewed edit,
H.264/AAC export, full playback, and SHA-256 readback after restart. The ZBook
launch, approved external storage, and the live Google account remain to be verified.
[Windows evidence](docs/validation/WINDOWS_GOOGLE_PHOTOS_2026-11-24.md)

## Google Photos on MacBook (2026-11-24 JST)

**TESTED_SYNTHETIC in the Mac editor.** Google Photos download guidance and
local video selection are available in the everyday workspace. The local file
route starts a first-cut candidate after an eligible import. With Desktop OAuth
configured, the optional Photos Picker flow waits for the user's selection to
finish, imports the chosen videos and starts a first-cut candidate in the Mac
app. Chrome verified this flow with a simulated provider through reviewed edit,
MP4 output, full decode and playback after restart. The live Google connection
requires the owner's Desktop OAuth settings and account consent.
[MacBook evidence and setup](docs/validation/MACOS_GOOGLE_PHOTOS_2026-11-24.md)

## Issue #37 — MacBook everyday launch (2026-11-24 JST)

**TESTED_SYNTHETIC on the physical MacBook.** `start-mac.command` opens the
local editor from Finder. The app uses the previously verified app-local
FFmpeg/ffprobe 8.0.3 pair and local Python environment on this Mac. Chrome ran
a normal one-video import, reviewed first cut, Japanese-captioned MP4 export,
full playback and restart readback. The two-upload recovery suite also passed.
The empty everyday workspace is separate from the synthetic tests.
[MacBook launch and evidence](docs/validation/MACOS_LOCAL_EDITOR_2026-11-24.md)

## Issue #37 — Windows runner verification (2026-11-24 JST)

**TESTED_SYNTHETIC on Windows Server 2025. Physical ZBook is BLOCKED.**
The existing manual workflow uses the checksum-pinned WinGet Gyan.FFmpeg 9.0.2
full build in a temporary package layout. Native discovery with a restricted
launch PATH, Python 24 cases and Node HTTP preflight passed. The Chrome flow
recovered two uploads without resending, applied the reviewed numerical first cut,
rendered a Japanese-captioned H.264/AAC MP4 and played to the end before and after
restart. Full decode and restart SHA-256 readback matched. All three CI jobs
passed, including four Linux Chrome flows and the offline regression suite.
[Manual CI](https://github.com/haji84/AI-VIDEO-STUDIO/actions/runs/45213580681)

Tool error JSON preserves Japanese under a legacy console encoding. The first-cut
and sync workers read Node's UTF-8 JSON explicitly, including when media paths
contain Japanese and spaces. The Mac's Tailscale client was online. The ZBook
endpoint, the distributed v2.x ZIP and its original failure location are still
pending. [Windows runner evidence](docs/validation/WINDOWS_MEDIA_GATE_A_2026-11-24.md) ·
[Implementation Draft #51](https://github.com/haji84/AI-VIDEO-STUDIO/pull/51)

## Issue #37 — MacBook verification (2026-11-23 JST)

Status: **TESTED_SYNTHETIC on a physical MacBook Pro / physical ZBook BLOCKED**.
Base main `e1bf222dfe0043e307e3fc3c122e2fe52423dac8`, resumed branch head
`7aff6b3bd0043c6873ee4c6328da61d45c3112ad`, tested source `de9d303f13500cd4be390748ea8fd57020c236e6`.
Using one canonical workspace path fixes completed-output recording and recovery
when macOS supplies a path through `/var`. Repository containment, a shared
workspace lock and output/report integrity checks passed.

On arm64 macOS 26.6.2, Chrome verified two retained uploads without a resend,
numerical first-cut review and apply, Japanese captions and original audio,
full playback, full decode and download SHA-256 after restart. Normal editing and
cross-workspace relinking also passed. FFmpeg and ffprobe discovery and the JSON
error cases passed. FFmpeg 8.0.3 was used for the full regression suite because
8.0 can under-report multichannel true peak. The separate saved-cut preview
worker stays Linux-only.

The distributed v2.x ZIP and ZBook exception location are still unavailable.
Actual Windows launches, FFmpeg 9.0.2, the approved storage target and off-network
phone acceptance remain pending. Product DoD remains open.
The tested code passed offline, Linux browser and Windows tool fixture CI.
[MacBook evidence and remaining gates](docs/validation/MACOS_MEDIA_GATE_A_2026-11-23.md) ·
[Implementation Draft #51](https://github.com/haji84/AI-VIDEO-STUDIO/pull/51) ·
[CI on the tested code](https://github.com/haji84/AI-VIDEO-STUDIO/actions/runs/45177252481)

## Earlier Linux Issue #37 unit — 2026-11-15 JST

Status: **TESTED_SYNTHETIC / physical ZBook and original ZIP BLOCKED**.
Base main `e1bf222dfe0043e307e3fc3c122e2fe52423dac8`; implementation `f26002df4e5be8fe0d97dee56d36ceed1d85020b` on
`fix/zbook-media-preflight-20261115`. Main's import/analysis/render tool discovery
and JSON guards are aligned; completed failed imports persist and can be retried
without resend. Shutdown drains mutations; unsupported-hard-link targets use a
no-overwrite copy fallback. Node196/Python78 and four actual Linux browser paths
passed, including two-upload recovery → reviewed numerical first-cut → Japanese
caption/source-audio MP4 → replay/full decode/restart SHA readback.

The exact v2.x ZIP and ZBook stack trace are absent, so their call site and physical
repair remain unverified. Main's latest observed hosted run40811805222 was green;
new branch/Windows CI is NOT_RUN. No main merge or remote/public deployment.
Evidence and remaining Gates A–E:
[validation](docs/validation/ZBOOK_MEDIA_GATE_A_2026-11-15.md).

## Integrated synthetic browser acceptance — PR24 (2026-10-29)

[PR24](https://github.com/haji84/AI-VIDEO-STUDIO/pull/24) is merged at main
`c6bbd8d6f72d2653f350d6a01f9daf1d5ab31a13`, tree `2175c9bde1a35ab6629c9d8cda95a939ee709dd5`.
[Main run40806270812](https://github.com/haji84/AI-VIDEO-STUDIO/actions/runs/40806270812), attempt1, passed both jobs and repeated both browser scopes.
The earlier first-success implementation head was:
`a767cc976a719cf325f0e717a3eab4d32e768b9c`, tree `3b0f6429e16277256e48a6a9ee272975538a2d22`.
[Manual run40804733070](https://github.com/haji84/AI-VIDEO-STUDIO/actions/runs/40804733070), attempt1, completed **SUCCESS** for both jobs.
Final documentation-head run40805679780 also passed both jobs before integration.
PR24 records the exact final-head and actual-main evidence.

On GitHub's standard Ubuntu24.04 runner, actual Chrome156.0.8078.47 with
Playwright1.64.1/Node24.22.1 passed both `PASS_SYNTHETIC_BROWSER` scopes:

- Existing editor: import, sync/first-cut preview and apply, explicit preserved
  original-audio trim, video trim/caption, Undo/Redo, JSON save/reload, BGM edits,
  actual output playback/download, QA hash match and whole-file decode.
  Output112,392bytes, SHA256 `ef867951a413ebca67a511c21f05cc048bd810a3516a7ac6fa1bcd0a95df572c`.
- Two-workspace relink: three source IDs from two files, dual MP4 video/BGM roles,
  wrong same-name rejection without changing the edit, partial-copy restart,
  explicit Open, restored history-only BGM, manual gain/restart and actual export.
  Output42,074bytes, SHA256 `3884487a5752a6a3c0c77a083767efb4257cf2eef1ece2baf2019e84424f4288`.
  Both outputs advanced in Chrome at960px width and fully decoded. Relink BGM
  amplitude was0.0879648742; originals and workspace A remained unchanged.

The separate offline job passed167 Node and60 Python test-case executions,
0 failures/errors/skips. Its distinct commands are enumerated in the validation
record; the two overlapping browser flows are not added to that total.

Retain the actual history: missing FFmpeg caused original-main run40788585989 to
fail; the first browser run40802909769 failed at an unlocalized wait; diagnostic
run40803673614 identified correctly preserved2-second original audio blocking a
1-second video-only trim. Explicit UI audio editing corrected the test sequence.
Product code, original assertions/timeouts, manual-only triggers and read-only
permissions were preserved. No private media, new service or product deployment.

This is synthetic Linux browser evidence. Windows/macOS/iPhone/Android, native
adapters, novice usability, authorized real11GB performance, semantic AI accuracy,
preview/export parity and full Product DoD remain open. Product status: IN_PROGRESS.
Detailed runtimes, hashes and failure history:
`docs/validation/BROWSER_ACCEPTANCE_2026-10-29.md`. Its historical pre-integration
wording is superseded by the actual-main record above. Static-caption/trim preview
parity is the next bounded existing requirement, implemented as the candidate below.

## Saved-cut visual preview — candidate-freeze record (2026-10-29)

The raw-source preview does not establish trim/caption export parity. A separate
explicit saved-cut preview now uses the checked saved-project bundle and existing
compositor with the exact export profile. It renders a visible window of at most
7 output seconds, preserves source clock offsets/rate, and keeps the session,
Undo/Redo, audio records, completed outputs and history unchanged.

The new Linux-only manager has one owned worker group, a 180-second absolute
lifetime through media validation, a bounded 2-second cleanup attempt, and four
held-or-opening media descriptors. Changed project/source/output evidence or stale
UI responses are refused. Source/output verification and streaming share the same
opened output descriptor. Ambiguous cleanup remains fail-closed; uninterruptible
OS/filesystem operations and Windows/macOS descendant cleanup are not claimed proven.

Actual local generated-media worker and API evidence is recorded in
`docs/validation/PREVIEW_PARITY_2026-10-29.md`. Preview/export frame comparisons
are bounded by measured one-profile-frame timing and compression tolerances,
not arbitrary subframe pixel identity. At candidate freeze, new actual-browser acceptance
is NOT_RUN in this workspace (no Chrome executable), with independent review and hosted
execution pending. The carrying implementation PR and its receipts record subsequent
exact-head/main acceptance and integration; this dated record does not predict them.
Physical acceptance and the overall Product DoD remain open.

## Integrated implementation: explicit source relinking (2026-10-29 JST)

Saved JSON can now be prepared in a new local workspace, followed by explicitly
selected original video/audio and a separate Open action. The entire current /
Undo / Redo source union is checked before adoption; original asset IDs, edits
and historical snapshots survive. Selected media is streamed and matched by
SHA256 plus actual probe information. An audiovisual MP4 used as both video and
BGM keeps both saved roles after one copy; audio-only bytes cannot supply video.
Current project/history stay unchanged through failed or partial uploads,
cancellation and restart. Verified registered copies can be reused after selecting
the JSON again; no restart automatically opens a pending candidate.

The final affected editor/project/local-store gate is 108/108 PASS, no skips,
including generated two-workspace restore -> Undo/Redo -> save/restart -> edit ->
actual MP4 export/full decode with historical-only BGM audibility. DOM-double and
static-module checks are not actual browser acceptance. Root review's valid
same-MP4 video/BGM compatibility finding was reproduced through existing import
and fixed with fresh per-target probe checks. Independent review also reproduced
a final-Open/delayed-response cancellation race; cancellation is now disabled and
guarded during final Open, and actual HTTP regression plus independent replay pass.
No additional code blocker remained before the final gate. PR #23 records the
final frozen-candidate audit and integration at the main/tree above.
Registry-write failure is not acknowledged success and can leave an unregistered
copied file; it is never admitted by scanning or claimed automatically reusable.
This bounded F1 flow is TESTED_SYNTHETIC on Linux. Full F1/F8/F9 and Product DoD
remain incomplete. Evidence: `docs/validation/SOURCE_RELINK_F1_2026-10-29.md`.
Implementation base: retained-output PR #22 main
`8f335b12ac0624e870b7187eaf24b04325c750bf`, tree
`2547d991dc338d771d415241ec2615858260ea2d`.

## Integrated implementation: retained output history (2026-10-29 JST)

A bounded journal now restores up to 50 recent completed output/report pairs.
Listing reads metadata; explicit selection checks fixed paths, file identities
and saved output/report digests. Earlier files are never deleted by the index.
Selection changes the output view only; project/history/current-job identity and
stale-report edit guards remain. History-write failure preserves latest-job
recovery. Genuine old-version migration can recover only the last completed
output, with report integrity beginning at migration and an unknown old timestamp.

Actual two-output/restart/download/report/decode acceptance and existing editor
regressions pass: 52/52 local-editor cases, no skips. Independent review's bounded
latest-job reader finding was fixed and independently retested. UI DOM-double and
module syntax checks are not actual browser acceptance. This slice is
TESTED_SYNTHETIC on Linux; F8 and Product DoD are still incomplete.
Evidence: `docs/validation/OUTPUT_HISTORY_F8_2026-10-29.md`. The carrying PR records
final advisory review, candidate/tree, merge and postmerge verification.
Implementation basis: PR #21 main `c0bdfaef9a91c8783c2f7bee1d3c78218c8e4c4a`,
tree `11c156f4b3f1ba5e388aba018dd09e4b90a0b78a`.

## Integrated acceptance: manual gain edit and fresh true-peak report (2026-10-29 JST)

The existing audio edit path now has actual HTTP/MP4 follow-through evidence:
explicit -6 dB gain -> Undo/Redo -> automatic save/restart -> saved JSON reopen ->
new MP4/report -> restart. The synthetic output peak changed from +2.6 to
-4.2 dBTP; source/imported media and earlier output/report bytes stayed unchanged.
New output/report identity, saved history, global-result scope and rejection of
stale project navigation passed. A repeatable generated-media integration test
and the eight existing inspection tests pass (9/9); no product-code change was
needed. Evidence: `docs/validation/TRUE_PEAK_MANUAL_EDIT_2026-10-29.md`.
This is TESTED_SYNTHETIC on Linux, not actual browser/device acceptance or full F8.
PR #21 records its integration and postmerge verification.

## Integrated implementation: F8 true-peak measurement (2026-10-29 JST)

[PR #20](https://github.com/haji84/AI-VIDEO-STUDIO/pull/20) integrated the true-peak
slice at main `80259d2f43c53254ac3b4ab7da87cef69e19a558`, tree
`d334434741245181ce251384f9ba08fd21156967`. It is TESTED_SYNTHETIC. Existing FFmpeg output inspection now records the whole selected
audio stream's maximum intersample peak, method, dBTP unit and 0.1 dB precision.
The -1.0 dBTP reference creates a REVIEW warning; it does not change audio or
guarantee a limiter, speech intelligibility or actual device playback quality.
Global measurements use whole-output review, with no fabricated clip location.
Unavailable/incomplete/old evidence is explicit; digital silence is separate.
24 targeted Python + 8 Node tests passed. Independent review has no unresolved
blocker after the global-navigation fix. The actual saved AAC MP4 is byte-identical
before/after; its formerly missed +2.6 dBTP peak now appears in the saved report.
Evidence: `docs/validation/TRUE_PEAK_F8_2026-10-29.md`; PR #20 records its exact
integration and postmerge checks. Full F8/Product DoD, hosted CI, GUI and physical acceptance remain open.

## Previous integrated checkpoint: static captions (2026-10-29 JST)

[PR #19](https://github.com/haji84/AI-VIDEO-STUDIO/pull/19) is squash-merged into
main `e79e5163759c31dd10e7adbe6af9bb55953f945e`, source tree
`f8fa30b1f68b5426e738b52027118b2fca0d480a`. All 172 source blobs matched the
tested source, including the 14 reviewed changed files. This static-caption
slice is TESTED_SYNTHETIC; F8 and the whole product remain IN_PROGRESS.
Real synthetic MP4 checks prove wrapping inside the safe area,
retained explicit lines, original audio and saved edit history; missing glyphs
and vertical overflow explicitly block export. Nine focused tests pass. Across
187 disjoint regression cases initially 184 passed and 3 lacked a Japanese font.
An additional official-font verification reran those unchanged 3 cases: all PASS.
Actual Japanese 130-character wrapping and 3 explicit lines now have verified
Linux MP4 raster/glyph/audio evidence. The initial results remain recorded;
there was no new full-suite run or hosted CI/device acceptance. No font is
bundled or installed system-wide. A security follow-up sets Pillow >=13.0,<14
and Python >=3.11; all 12 caption/Japanese integration cases and both Japanese
MP4s were verified again under actual Pillow 13.0.0. After merge, the integration
agent reran caption 9 + Japanese manifest 2: 11/11 PASS under
Pillow 13.0.0. Hosted CI and Docker build remain NOT_RUN. Detailed evidence and exact remaining
gates: `docs/validation/CAPTION_RASTER_F8_2026-10-28.md`.

The local GUI execution environment remains BLOCKED/BROWSER_EXECUTABLE_UNAVAILABLE (exit 2).
Playwright 1.62.1 is present, but the matching Chromium is absent. One permitted
official download on 2026-10-29 JST returned 195 bytes of "Site Unavailable"
HTML, not a browser ZIP. That browser acceptance attempt stopped before
browser/server startup; the HTTP acceptance above is separate. The failed
download was not repeated. The candidate above adds an installed-Chrome hosted
execution route; both bounded synthetic browser flows passed run40804733070 as
recorded above. Native iPhone/Android/Windows/macOS, novice and preview/export
parity acceptance remain unverified for this editor.

The manual gain follow-through and bounded output history are TESTED_SYNTHETIC.
Explicit source relinking into a new workspace is integrated through PR #23;
its bounded Linux Chrome relink flow now passes; physical-device acceptance and
the broader project workflow remain unfinished.
Intelligibility, automatic repair, limiter guarantees, real large-media performance
and all platform goals remain open. Exact continuation: `docs/work/WORK_CHECKPOINT.md`. The dated sections below are history,
including their old "current" test totals and implementation limits.

## Prior Work implementation (output freeze/cadence F8-B, 2026-10-21)

The existing full-output scan now records still/freeze intervals >=1s and aggregate
output PTS interval changes in the same disk-backed decode pass. REVIEW only:
intentional still images/VFR remain user decisions. Open frozen tails stop at
actual video end; missing video/audio/corrupt packet/frame-count/identity gates
remain. Valid one-frame output reports insufficient cadence evidence instead of
a broken decode. Findings retain time/clip references and saved output identity.
GUI names, scope and legacy-report coverage are explicit. No automatic repair.

Actual synthetic HTTP static4s output -> persisted warning -> restart -> exact
clip navigation -> explicit manual trim -> new0.812s checked MP4/full decode
passed; source unchanged. CFR moving negative, true variable PTS positive,
mid-clip hold and video-only tail regressions pass. Current177 tests PASS (122 Node +42 engine/cloud +3 audio +10 legacy).
Independent final review APPROVE; no blocking findings. PR #18 integrated at
1348c88bd9b482d0b501da918b3561a909aa16f4; source tree4655cea34ebfc5f3ce17e3e8250a5cb00d02816f
matched tested source. Postmerge29 editor and17 actual output/audio QA tests PASS; evidence: `docs/validation/OUTPUT_FREEZE_F8_2026-10-21.md`.
F8 remains partial: caption bounds, intelligibility/true peak, causal/source-frame
checks, bounded repair and real-device acceptance are unfinished.

P1 PR #17 integrated at bb872b8f9aeb9b85659d88cff59719ddd56d909c,
source381d740874cfe93a44287ee8644f1f0d7e3d1b8f matched, postmerge27 editor+11
actual-signal/proposal/output PASS. Checkpoint main0be8e706a8c42486706e5a854d9ae70ecdcd6ce2.

## Prior Work implementation (first-cut P1, 2026-10-21)

Existing signal extractor/planner connected to private revision/source-bound
candidates, persistent reports and explicit video-only replacement in the local
editor. Master at shared zero; <=8 verified zero-drift cameras and <=20min per
input/event span. Unverified cameras excluded visibly. Incomplete/gapped/stale
reports, changed source bytes, effects/split replacement and audio truncation
refused. Four-bus audio selections/settings stay exact. Individual cut previews
and normal manual caption/history/save/restart are wired; browser remains blocked.

Actual generated HTTP -> analysis -> restart -> explicit apply -> Undo/Redo ->
restart -> manual caption -> selected-camera MP4/full decode passed. Preserved
440Hz master +880Hz extra buses; unintended660Hz camera sound absent. Full suite
171 PASS (120 Node +38 engine/cloud +3 audio +10 legacy). Shared analysis manager
keeps busy until durable journal, exposes missing/changed reports as failure.
Delayed audio clock and disguised reference-container regressions fixed.
F3/F4 partial TESTED_SYNTHETIC, not learned semantic AI or complete device support.
Evidence: `docs/validation/FIRST_CUT_P1_2026-10-21.md`.

S1 PR #16 integrated at fbad7612905a3b4b3a3d0fdde21bccbed571f264,
source tree8e482a686f8f12ccb246f3ca750fe75e8d3d3fa6 matched; postmerge23 editor
and13 sync/saved-output PASS. S1 checkpoint mainb6b755ff41914ac908cddc7eedad34597738b394.

## Prior Work implementation (sync candidates S1, 2026-10-21)

Existing local audio-correlation engine is connected to read-only candidates,
private SHA/revision-bound reports, restart recovery and explicit confirmation.
No analysis auto-verifies a camera. Weak/silent/missing audio, changed files,
stale evidence, confirmed targets and unsupported drift fail closed. Two common
scene previews and manual fallback are wired; actual browser/paired playback
remains BLOCKED. Shared-clock camera choice and legacy manifest rebasing fix
nonzero-offset camera-only MP4 export without changing selected soundtrack.

Full local suite156 PASS:112 Node +31 engine/cloud +3 audio +10 legacy.
Actual synthetic HTTP analysis -> restart -> confirm -> camera output/decode,
red-camera pixels and original-audio RMS0.1537 passed. Offset2.0s, audio agreement
0.998, uniqueness0.591. F2 remains partial TESTED_SYNTHETIC; drift/common-event
vision, real footage and physical platforms are not accepted. Independent review
found no Critical/Important issues. Evidence: `docs/validation/SYNC_CANDIDATES_S1_2026-10-21.md`.

A1 PR #15 main30d758bd1cb2f374a729632757dc451fdf0f3078/tree03ae10aea63401e76b82c71820e33632b9f3c49b
verified; post-merge18 editor+8 actual-output PASS. Previous checkpoint main7fed306e67da59c59dadf03c1a89000a55b450d6.

## Prior Work implementation (audio controls A1, 2026-10-21)

The local desktop UI now exposes existing per-clip audio start/end, source trim,
speed, gain, loop, fade-in/out and explicit removal. Shared pure operations use
the existing version1 validator and actual renderer. Custom audio/ducking data
is preserved; manually changed automatic slots become independent audio so later
video edits cannot overwrite their timing. No inferred tracks or automatic clamp.
Actual HTTP edit -> undo/redo -> remove/undo -> disk restart -> real MP4 proves
selected1320Hz at1–3s, retained440Hz original audio and fade amplitude ratios
0.1244/0.1264. Sources unchanged. UI DOM/browser acceptance remains BLOCKED.
Evidence: `docs/validation/AUDIO_CONTROLS_A1_2026-10-21.md`.
Current full local suite:146 PASS (107 Node +26 engine/cloud +3 audio +10 legacy).
Independent review's Undo/Redo wrong-target removal was reproduced RED and fixed
GREEN with the real panel module in a DOM stub; no implicit target fallback.
F4/F6 remain partial TESTED_SYNTHETIC; native platforms/novices not accepted.

M4-A PR #14 integrated at c480cfe87fcb238dd4736e4747272d7405695c88;
verified tree3d508ef23431f1735900289d606419d9f183403b. Post-merge11 editor +15
actual-output/QA tests passed. Last checkpoint maincc8974f8460b69899558814237c2d7289c250c1b.

## Prior Work implementation (M4-A, 2026-10-21)

Full-output technical inspection is connected to the saved-project renderer.
Every video frame/selected audio stream is decoded, container/decoded frame
counts compared when available, black/silent intervals and sample peaks measured.
Selected missing audio tails are inspected on the output media clock; explicit
absent/muted audio is preserved. Portable reports bind output SHA256, project
revision and clip references. Local API/journal restores reports; a manual re-edit
and fresh render can remove a known synthetic fault without overwriting output.

**F8: TESTED_SYNTHETIC, still incomplete.** CHECKED_LIMITED is a limited technical
result. Black/silence remain REVIEW. No automatic subjective edits, freeze/cadence,
caption raster safe-bound, speech intelligibility, true-peak or semantic pass.
Review found short-audio-tail and legacy-report false-clean cases; regression
tests and fixes added. Late packet corruption silently skipped by FFmpeg is now
detected through decoded/container frame-count disagreement.
GUI browser acceptance remains BLOCKED; no physical/novice result added.
Full local suite: 139 PASS (100 Node +26 engine/cloud +3 audio +10 legacy).
Evidence: `docs/validation/OUTPUT_INSPECTION_M4A_2026-10-21.md`.

M3 PR #13 integrated at fba046fedac395f0709c7c9faab615ce6cdc801f, source tree
a17a03351c892ecebe27580442a038e103af8294 matched local tests. Post-merge 7 editor
and 8 saved-output tests passed. M1–M3 checkpoint commit912ba3aa8d422a535cb37fe55dcc4ae520636d7b.

## Prior Work implementation (M3, 2026-10-21)

Local desktop editor source/server added; launch: `apps/local-editor/README.md`.
Actual loopback API covers source import -> trim/caption edit -> history ->
save/restart/reopen -> M2 render -> MP4 download/full decode. Seven new HTTP/pure
edit cases pass, including workspace locking, stale-tab refusal, explicit audio
selection and unsupported-caption preservation. **128 tests PASS** total.

F4 UI is IMPLEMENTING, not complete: actual browser acceptance is BLOCKED because
this runtime has Playwright but no browser executable, and CDN probe timed out.
`node apps/local-editor/browser-acceptance.mjs` returned BLOCKED, code2.
Evidence/resumption: `docs/validation/LOCAL_EDITOR_M3_2026-10-21.md`.
No physical browser/device/novice success claimed. No deployment or paid service.
M2 PR #12 integrated as `8ae096242752b46ce652505fd9ddc43c7b01ebd2`, verified
tree37d5fe12128f04ef1f0c42482785c8bb57513b7d; post-merge 8 output tests passed.

## Prior Work implementation (M2, 2026-10-21)

Saved common audio timeline is now connected to local FFmpeg output:
`python -m engine.render_saved_project --help`. Source/narration/BGM/SFX timing,
gain/mute, fades, selected-tail loop and duck intervals verified by actual
decoded synthetic PCM. Empty selection is silent; delayed audio keeps its media
clock. No narration model, mobile GUI or physical platform acceptance claimed.
Current total: **121 tests PASS** (89 Node + 19 engine/cloud + 3 audio + 10 legacy).
Independent review's delayed-stream and un-hashed playlist findings have failing
regressions and fixes. Evidence: `docs/validation/SAVED_PROJECT_AUDIO_M2_2026-10-21.md`.
M1 merged as PR #11, main `02a0e2d8200d02d157ab8dc48e1f28b70a1b2ddd`;
remote source tree matched local tests; post-merge pipeline passed.

F6 connected reference mixing is `TESTED_SYNTHETIC`; device preview/export
parity and real speech quality remain unverified. Next unblocked work is the
beginner local editor, then native adapters and real-data gates. Product overall
remains IN_PROGRESS. No paid/cloud/public-product activation.

## Prior Work implementation (M1, 2026-10-21)

**Product: IN_PROGRESS, not complete.** Portable project/save/reopen and checked
FFmpeg handoff are `TESTED_SYNTHETIC`. See
`docs/validation/DURABLE_PROJECT_M1_2026-10-21.md` and `packages/project/README.md`.
Current run: 114 tests pass (88 Node, 13 engine/cloud, 3 audio, 10 legacy).
Saved/reopened/relinked three-camera edit -> H.264/AAC MP4 -> complete decode +
selected soundtrack FFT + frame/caption pixels + unchanged source hashes pass
on Linux. Independent review findings have regression fixes.

| Goal | Actual current classification/evidence |
|---|---|
| F1 project/history/relink | TESTED_SYNTHETIC: v1 JSON, disk I/O, 50-step history, hashes, migration; phone UI/autosave pending |
| F2 multi-camera | TESTED_SYNTHETIC: numerical sync/proposals + saved 3-camera/split export; real drift/manual UX pending |
| F3 local semantic AI | NOT_STARTED: signal scoring exists, trained model accuracy unproven |
| F4 beginner manual UI | NOT_STARTED for new portable editor; legacy/prototype UI is not final acceptance |
| F5 effects | TESTED_SYNTHETIC static caption renderer; other effect data needs renderer/preview parity |
| F6 four-bus sound | TESTED_SYNTHETIC separate mixer + persistent definitions; common-timeline mixer pending |
| F7 Japanese persisted voice | NOT_STARTED: browser speech is not an exported narration file |
| F8 export/self-QA | TESTED_SYNTHETIC whole decode/streams and sample frame/audio checks; full defect/self-repair coverage pending |
| F9 devices | BLOCKED for physical acceptance in this Linux runtime; no four-platform E2E pass claimed |

Next path: common project -> four-bus rendering -> beginner local editor ->
native adapters/real footage/model evaluation -> full acceptance.
Earlier sections below are historical evidence, not a later success override.

## Verified in prepared source package

- Current sandbox re-run: **41/41 tests PASS** (21 Node, 7 Python engine, 3 Python audio, 10 Python legacy), on synthetic media / mocked cloud. Details: `docs/validation/CURRENT_INTEGRATION_REPORT.md`.
- GitHub source preservation is confirmed only by checking an actual remote commit SHA and its file tree; a local ZIP or bundle alone is not proof.

## Verified within earlier offline prototype scope

- `engine/` supports basic manifest-based FFmpeg composition on synthetic media; NOT verified on real 11 GB multi-camera footage.
- `cloud/` includes upload/session/job simulation and render pipeline tests using mocked R2/D1; real Cloudflare/Cloud Run deployment **not completed**.
- `prototypes/audio/` contains a genuine FFmpeg audio mix prototype for original audio, narration, BGM, and SE on short synthetic clips; iPhone/Android export unverified.
- iPhone Safari browser capability check **received as owner-provided physical-device JSON** (2026-10-21 UTC); short playback progression, 3-frame sampling, Japanese browser TTS completion, synthetic caption preview and synthetic MP4 creation are reported. Source footage was not uploaded. See `docs/validation/IOS_SAFARI_BROWSER_RESULT_2026-10-21.md`. This is NOT native iOS editing or original-footage export.

## Required next acceptance

1. Review actual iPhone capabilities with device logs and a short owned MP4; verify decoded input, TTS file creation, animated caption preview and exported MP4 equivalence.
2. Design shared JSON project/timeline/audio/effect schema with migrations and deterministic preview/export transforms.
3. Implement local-first iOS native slice with video/audio mixer, preview, save/reopen, export.
4. Repeat on Android with native backend. Confirm Windows/macOS independent operation.
5. Test 1, 2, and 3+ camera sources with sync confidence and deliberate offset / silence cases.
6. Evaluate local ASR / scene understanding and record quality metrics. Never claim expert correctness from a synthetic clip.
7. Implement technical full-output QA and bounded auto-repair with checksums and logs.

## Boundaries

- No paid services or Cloudflare R2 activation without explicit owner approval.
- No access to GORIQ services or credentials. Future integration is a separately designed adapter.
- Keep original media immutable; video project/data stored locally unless owner opts into transfer.
- Cloud billing/marketplace and public launch deferred until a separate owner decision.

If a test has not run on a physical phone with an actual MP4 export, its state is **UNVERIFIED**, not PASS.

## L0 proposal / device-lab development (2026-10-21)

- Scope: signal-assisted first-cut proposal, **not** trained AI semantic editing.
- Added offline FFmpeg numerical signal extractor and deterministic browser/Node edit planner with verified clock-source gating and decision evidence. Portable 3-camera synthetic media → FFmpeg analysis → edit proposal → FFmpeg MP4 → whole-file decode tested. See `docs/validation/LOCAL_FIRST_CUT_2026-10-21.md` for commands and test scope.
- Added standalone smartphone/desktop capability/preview test page. Owner-provided iPhone Safari JSON now supports **partial physical browser acceptance only**; no native app E2E or full original-video export has been observed. Android, Windows, Mac physical device acceptance remains `NOT_RUN`. See `docs/validation/IOS_SAFARI_BROWSER_RESULT_2026-10-21.md`.
- These additions are distinct from the prior v0.3.1 synthetic 41/41 baseline. Do not add test counts from repeated runs as unique completed product requirements.
- Public repository means source is readable. It does not mean a public video-processing service has been deployed or user media sent anywhere.
- No R2, payment, cloud GPU, GORIQ, real training footage, or app distribution is authorized by this change.


## Selected-video 4-second browser export prototype (2026-10-21)

- Added an opt-in, no-upload, 640×360, silent, max 4-second source-video+animated-caption MP4 recorder to the Device Lab. It is a separate button from the old artificial test clip.
- Headless desktop Chromium with a generated H.264/AAC test video: selected video → composited preview → H.264 MP4 → page replay and independent FFmpeg whole-file decode PASS. Static no-network/safety tests 8/8 PASS. Details: `docs/validation/SELECTED_VIDEO_BROWSER_EXPORT_2026-10-21.md`.
- **iPhone Safari selected-video export: NOT_RUN.** Prior physical iPhone result proves only synthetic MP4 creation, not real-source video export.
- Original audio, narration, BGM/SE, full-duration rendering, native apps and AI semantic editing remain UNVERIFIED/NOT IMPLEMENTED.
- Device Lab GitHub Pages is test-interface-only, not product distribution. No original media uploaded.


## Short local browser audio-mix experiment (2026-10-21)

- Added separate static `prototypes/device-lab/AUDIO_MIX_LAB.html`, not a replacement for the primary device lab and not part of the production editor. It imports a local MP4 and optionally BGM/SE/narration files, routes the chosen original soundtrack and audio files through Web Audio, overlays a caption and exports a short clip as browser MediaRecorder MP4.
- Linux development **Chromium** test with synthetic 8-second H.264/AAC video and synthetic 440/660/880/990 Hz audio: original-only, music-only and four-bus scenarios passed. Generated MP4 H.264/Opus decoded and audio FFT verified four distinct sources and SE timing. Static tests 11/11 PASS. See `docs/validation/BROWSER_AUDIO_MIX_2026-10-21.md`.
- **Physical iPhone Safari mixed-audio MP4 export: NOT_RUN.** Browser output used Opus in MP4 on Chromium, and variable frame timestamp warnings were observed. Exact cross-device audio compatibility and A/V timing remain unverified.
- Japanese AI voice generation, BGM ducking, full-length non-destructive editing and Android/native iOS editor still **NOT COMPLETE**. Commercial/public product and R2 remain off.


## iPhone original-sound acceptance gate, 2026-10-21

- Narration sound was reported by owner, but not specifically verified as the original selected-video audio in a saved MP4; original soundtrack preservation remains **NOT VERIFIED** on iPhone.
- Diagnostic audio page now isolates original video audio from loaded BGM/SE/narration by a dedicated source-only button and records separate browser replay + explicit human audio/caption/files checks. Browser-side waveform RMS telemetry is advisory only.
- Local dev tests: 14/14 static Node PASS, two desktop Chromium exported short H.264+Opus MP4s passed FFmpeg decode and browser replay. FFT of source-only output proved 440Hz original audio present and selected 660/990Hz extra audio absent. See `docs/validation/IPHONE_ORIGINAL_AUDIO_ACCEPTANCE_2026-10-21.md`.
- Physical iPhone source-audio/caption saved-MP4 replay: **NOT_RUN**, and Opus in MP4 may be incompatible with Safari. No native/full-duration functionality claimed.


## Physical iPhone source-video + original-sound + caption (owner report, 2026-10-21)

- **USER-REPORTED BROWSER PASS** for the short, 640×360, approximately four-second diagnostic: screenshot shows actual selected footage with test caption and four checked owner confirmations (selected footage, caption, audible original sound, and saved MP4 replay via iPhone Files app).
- This supersedes the earlier **NOT_RUN** marker for the **specific short browser source-only test**, not for native/full-duration audio-video export. No actual MP4 bytes or device JSON are available for independent codec, audio-spectrum or full-file validation.
- Next acceptance: receive anonymized `aivs-audio-mix-results.json`, then test iPhone BGM+SE mixing and separately validate the saved MP4. Details: `docs/validation/IOS_SOURCE_AUDIO_CAPTION_OWNER_REPORT_2026-10-21.md`.


## Latest iPhone audio result: silent original source (2026-10-21)

- **LATEST PHYSICAL iPhone REPORT = FAIL/INCOMPLETE for original soundtrack.** Owner-supplied 2026-10-21T08:37:53Z JSON shows a playable 613669-byte `SOURCE_ONLY` MP4 Blob and visible original footage/caption, but `originalSoundAudible=false`, `originalSignalPeakRms=0`, `outputSignalPeakRms=0` across 241 samples. This overrides the earlier provisional owner screenshot's checked sound item for the same milestone. The original source audio did not pass.
- BGM was rejected by the local prototype file size guard and SE by its 90-second decode-duration guard; neither was included in the source-only MP4.
- Added a **separate local compatibility diagnostic** `prototypes/device-lab/AUDIO_COMPAT_LAB.html`: iOS defaults to MP4 `decodeAudioData` + `AudioBufferSource` path (96 MiB cap) and fails closed on silent source/output WebAudio measurements. Desktop Chromium synthetic audio trial passed; negative (opening silence) failed safely, static 10/10 tests passed. **Physical iPhone compatibility fix still UNVERIFIED.** See `docs/validation/IOS_ORIGINAL_AUDIO_ZERO_2026-10-21.md`.


## Newer iPhone decoded-buffer trial (2026-10-21, latest evidence)

- Owner-submitted JSON (`2026-10-21T09:04:32Z`) confirms the iOS `DECODED_BUFFER` route produced **nonzero** input/output browser Web Audio signals: buffer RMS 0.00454; original 0.048032; output 0.060492, versus zero in the earlier trial. 394937-byte 3.88s source-only MP4 was created. The user checked source visible, caption visible, original sound audible, Files replay.
- **Acceptance remains INCOMPLETE:** `replay.status=NOT_RUN` and `browserReplayConfirmed=false` in the newest JSON. There is no independent inspection of exported MP4 audio bytes, actual codec or A/V sync. The latest evidence supersedes earlier *zero-signal* findings for this test but does not establish full native mobile export.
- Optional SE source rejected by the prototype's `AUDIO_DURATION_INVALID_OR_TOO_LONG` guard; source-only export contained no SE/BGM/narration. See `docs/validation/IOS_BUFFER_AUDIO_OWNER_RETEST_2026-10-21.md`.
