## Verified successful publication — 31 December 2026
Recovery run 52978349488 succeeded through the production asynchronous video_url path. Instagram media ID 17953732017359904: https://www.instagram.com/reel/DhnZ4FNAq53/ . YouTube video s9Pzb4f6b6Y: https://www.youtube.com/watch?v=s9Pzb4f6b6Y . Both used the identical converted MP4 SHA-256 bda4e10e6401443a8fdb2f4f9d791fb0b75c79b2657194bdc179cde3eca2e590, derived from the original Drive source hash b8768450036bd673d8eceef82ea967164f93fcc16913156756e5025eee2a8ec5. All prior failure records are historical; publication succeeded later. Do not retry or clear any attempt markers.

Read-only cloud verification run 52979010192 passed all 41 tests and queried the published Instagram caption and YouTube snippet/status. Both exactly matched reviewed metadata, with #watrmark #printyourmark plus product-relevant hashtags. YouTube title: Custom Printed Coasters for Cafés & Restaurants | Watrmark. YouTube uploadStatus=processed, privacyStatus=public, selfDeclaredMadeForKids=false were confirmed. Private Drive permissions and exact account/channel checks passed. Drive currently contains one supported file and zero unused files, so the next scheduled day intentionally skips unless a new upload is added. Future new videos use automatic validated MP4 conversion and the proven temporary-link upload path; images and no-media skips retain existing behavior. Local Mac wakefulness is not required for scheduled cloud publishing. The 11:00 IST cron is still best effort, not a punctuality guarantee.

## Asynchronous Meta video upload and reviewed search wording — 31 December 2026
The normalized MP4 in run 52977021029 passed full validation (1080 x 1920, 21.545 seconds, H.264/AAC) but Meta resumable transfer still returned HTTP 400 ProcessingFailedError before media_publish. Read-only inspections found the failed container stuck IN_PROGRESS. Do not claim conversion alone fixed publication.

The publisher now uses Meta's official asynchronous video_url method. Only the selected, already-approved public marketing MP4 is temporarily served from the GitHub runner through a free Cloudflare Quick Tunnel; the Drive originals and folders remain private. A localhost-only server exposes a single random 256-bit path, supports range reads, denies all other paths, has no directory listing, and never serves credentials. The official cloudflared release is checksum-pinned. The child receives no Actions secrets. Temporary URLs/logs never enter repository state or public logs. Both server and tunnel close once Meta processing finishes or fails. No video is committed to git, no paid plan or Cloudflare account is added. Quick Tunnels are best effort, without an uptime guarantee. A tunnel failure stops publication.

The owner's current request authorizes finishing publication after fixing the failed transfer, including url_recovery=true with its own separate attempt marker. It must match the latest verified failed conversion attempt, retain all prior markers, confirm zero Instagram posts today and zero YouTube attempts, and validate source hashes before publishing. No scheduled run may auto-activate recovery. Current footage was reviewed visually: round printed coasters, with Marathi text interludes. It is not a tissue video. metadata/<original-source-sha256>.json pins the reviewed caption, natural product keywords, YouTube title, mandatory #watrmark #printyourmark and three relevant hashtags. Metadata hash is recorded before publishing and verified again. No unsupported Amazon link, price, material or performance claims are added. Unknown future footage uses truthful generic custom-printing wording until reviewed product metadata is available; never guess a product from a filename. Keep captions respectful and do not promise SEO rankings.

## Automatic video conversion and owner-authorized recovery — 31 December 2026
The owner explicitly requested converting the failed video and publishing it to Instagram and YouTube, plus automatic conversion for future uploads. This authorizes one `convert_recovery=true` run and supersedes the earlier stop instruction for that specific recovery. Keep both earlier attempts intact. The new conversion attempt must verify the latest failed run never called media_publish, the exact source hashes match, no Instagram post exists today, and no YouTube attempt exists. Never reuse or clear an ambiguous attempt.

Every new video is normalized privately with FFmpeg to fast-start MP4, H.264 progressive yuv420p, closed GOP, 30 fps, maximum 1080 x 1920 while preserving aspect ratio without cropping, and existing audio encoded as AAC stereo 48 kHz / 128 kbps. No music, images, overlays, trimming or new soundtrack is added. Original Drive bytes remain unchanged. Converted output is fully decoded and checked for codecs, dimensions, duration, size, moov-before-mdat and absence of edit lists before recording an attempt. Unsupported/corrupt/HDR or out-of-duration media fails without a substitute post. No-audio videos stay silent. This replaces the earlier original-upload-byte requirement for platform payloads; source hashes still prevent repeats, while video_sha256 pins the same converted MP4 for both platforms. Do not commit video files or service-account credentials. FFmpeg runs on free GitHub Actions, independent of the Mac. Scheduled runs do not activate conversion recovery themselves. Exact scheduling and platform acceptance remain best effort.

## Direct YouTube uploads — connected and enabled
The owner rejected Windsor and requested the same free GitHub arrangement for YouTube. Use only direct YouTube Data API uploads from this workflow. Channel: https://www.youtube.com/@Watrmark_Printyourmark, verified public channel ID UCDc0U60EufTWvs8EdpM1XAg. Owner confirmed general audience, not specifically made for children. No Windsor dependency or connection is authorized.

When YOUTUBE_ENABLED=true, the same Drive video is uploaded to YouTube after successful Instagram publication in the same scheduled run. Images and empty-queue days do not upload to YouTube. Platform processing prevents a guarantee of simultaneous public appearance. OAuth scopes are youtube.upload and youtube.readonly, with the authorized-user JSON stored only in Actions secret YOUTUBE_OAUTH_JSON. The channel is pinned and checked before upload. No live YouTube upload is authorized as a setup test. Use check_only=true for read-only preflight before enabling the flag. Owner-only Google authorization is configured in project astute-asset-519321-a5; only info.watrmark@gmail.com may authorize that client. YOUTUBE_OAUTH_JSON is saved securely and YOUTUBE_ENABLED=true. Cloud preflight 52975743819 verified the exact channel with YouTube enabled. No YouTube video was uploaded by that preflight. The original external client in watrmark-instagram-uploads is unused.

YouTube attempted/submitted/published records prevent blind retries. Preserve them even if processing fails or public visibility is blocked. The workflow saves all outcome markers even if publishing raises an error. A submitted video ID is not confirmed public publishing. Never clear markers or retry an ambiguous upload without checking Studio. Generic factual metadata uses the existing Watrmark caption and a dated custom-printing title; do not invent product-specific claims or Amazon links. Keep original video bytes and audio, without adding music.

## Active publishing mode: uploaded images and videos only

The owner confirmed on 31 December 2026: use new media added to the Watrmark Instagram Uploads Drive folder and its subfolders. Publish at most one oldest unused file per India day. If there is no unused image or video, save an intentional skipped record and post nothing for the rest of that day. Never generate cards or images or substitute catalogue assets. Do not repost a deleted Instagram post; retain all previous attempt and published records.

Supported uploads: JPEG, PNG, WebP, MOV and MP4. Images become a single image post; videos become Reels with original audio. Images are converted to RGB JPEG, resized if needed and EXIF removed; no cropping, overlays or generated elements. Crop images yourself to 4:5 through 1.91:1 before uploading. The JPEG is hosted in this public repository for Meta to fetch, so upload only approved public marketing material. Videos are transferred privately to Meta without committing the video. Carousel grouping is not automatic.

The daily GitHub workflow runs reels.py and ignores dated content JSON. It scans the upload root, Videos, Other Products and New Year Cocktail Tissues, including subfolders, in creation-time order. Original Drive IDs and source-byte hashes prevent repeats across folders and copied files. An attempted file is never automatically retried. Invalid media or missing access fails without a fallback. Empty-queue skips are expected, not publishing failures.

Required private access: enable Google Drive API, create a dedicated service account with no project roles, share the Watrmark Instagram Uploads root with that account as Viewer, and save its complete key JSON only in the GitHub Actions secret DRIVE_SERVICE_ACCOUNT_JSON. The folder IDs are configured in reels.py; DRIVE_FOLDER_ID is no longer needed. Preserve INSTAGRAM_TOKEN_INITIAL and PUBLISH_ENABLED. Private Drive access was connected on 31 December 2026 using the dedicated instagram-drive-reader service account in project watrmark-instagram-uploads. The upload root is shared as Viewer and DRIVE_SERVICE_ACCOUNT_JSON is saved in Actions secrets. Local read and video-download checks passed; canEdit and canAddChildren are false. GitHub cloud preflight run 52836981182 passed all 18 tests, private Drive listing/download and exact Instagram account checks; the publishing job was skipped intentionally. This proves connection readiness, not a live Reel publication. Recheck current access when diagnosing failures. Missing or revoked credentials stop publishing. Never paste keys into chat or commit them.

Captions remain clean, truthful, respectful and include #watrmark and #printyourmark. Do not infer product facts or Amazon links from a filename. The current runtime caption is a neutral Watrmark contact caption; product-specific captions require reviewed metadata before future support is added. No paid service is required. GitHub scheduling remains best effort. Historical instructions below do not authorize generated posts or daily content generation. Use workflow_dispatch with check_only=true for a read-only Drive download and exact Instagram account check; this never records an attempt or creates media.

# Watrmark Instagram daily publisher

A daily Codex content task writes dated JSON to this public repository. GitHub
Actions renders one JPEG post or carousel and publishes through Meta's official
Instagram API at **11:00 AM Asia/Kolkata** (05:30 UTC). Scheduled runs can be late
or dropped by GitHub. Daily posting does not guarantee reach or follower growth.

There is no paid posting service, AI API, or hosting dependency in this package.
GitHub account limits and the owner's existing ChatGPT access still apply.

## Setup status — 23 December 2026

- Seven posts for 24–30 December: present; 25 JPEG slides passed offline checks.
- Existing `Watrmark Instagram Content` task: verified active, starting
  31 December at 09:00 Asia/Kolkata. Do not create a duplicate.
- Meta app `Watrmark Daily Publisher`: created, owned by Watrmark.
- Instagram tester invitation: accepted for `@watrmarkprintyourmark`.
- Unified Login configuration: `1884124739300008`; system-user access token,
  expiration shown as Never. Revocation can still invalidate it.
- `INSTAGRAM_TOKEN_INITIAL`: saved in GitHub Actions secrets by the owner-authorized
  setup. Its value must never appear in files, logs, issues, PRs, or chat.
- Owner approved activation on 23 December. Unified Login changes are merged,
  and repository Actions variable `PUBLISH_ENABLED=true` is saved. Workflow
  enabled; first scheduled attempt is 24 December at 11:00 IST. No live post
  or manual dispatch has run yet; delivery remains unverified.

## Meta connection

New apps use [Instagram API with Unified Login](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-unified-login).
This publisher uses `graph.facebook.com/v27.0`, and discovers Instagram assets via
`me/assigned_instagram_accounts`. It requires both the expected username and
Instagram account ID `17841478004134304` before creating any media.

The configuration requests `instagram_basic`, `instagram_content_publish`, and
`instagram_manage_messages`. Meta's Unified Login configuration makes messages
mandatory; the publisher never calls messaging APIs. Optional ads and comment
permissions were removed. No ad account was selected during authorization.

Store the generated Business Integration System User Access Token only as the
repository Actions secret `INSTAGRAM_TOKEN_INITIAL`. The obsolete
`TOKEN_ENCRYPTION_KEY` secret and public encrypted-token storage are no longer
used. Do not call the Instagram Login refresh endpoint with this token type.
If authorization fails, reconnect in Meta and securely update the secret.

## Activation and daily behavior

1. Review and install the Unified Login changes; review the upcoming dated JSON.
2. When the owner approves public posting, set the repository Actions **variable**
   `PUBLISH_ENABLED` to `true`. Leave it absent or false until then.
3. The next eligible scheduled run checks the token and switch, runs offline
   tests, renders today's approved content, and verifies the exact account.
4. It saves images and a run-bound attempted marker to the default branch before
   creating media. A successful publish records the media ID.

Manual workflow dispatch can also publish if the switch is true. Do not dispatch
or enable posting without owner authorization. Only the default branch can run
the publishing job. The content date is resolved once using India time.

If an attempted marker exists, automatic retries skip that date. A failure may
have published despite a missing success marker. Check the live Instagram account
and Actions logs before considering recovery; never blindly delete markers.

Public images are immutable raw GitHub URLs for a committed SHA. Captions append
Watrmark phone, email and website before at most five hashtags. The renderer uses
original text cards without recreating the official logo or customer imagery.

## Offline verification

Use Python 3.12, install requirements.txt, and provide DejaVu Sans and DejaVu Sans
Bold at the Linux paths in publisher.py. Run `python -B -m unittest -v`.
Tests block real Requests calls and simulate account discovery, single-image and
carousel publishing, retry protection, invalid content, and sanitized failures.
On macOS, optional test fonts can be placed in `../fonts/` using those filenames.
No test contacts Meta, pushes Git, or reads real credentials.


## Existing product photo posts

The six New Year posts dated 24–29 December use `photos` instead of `slides`:
three approved listing JPEGs for each design, with its matching Amazon link.
Photos are downloaded only from Watrmark's approved listing-gallery path,
verified against the reviewed SHA-256 and Instagram JPEG limits, then saved
unchanged to the existing public/day media path. No cropping, text overlay,
new illustration or synthetic scene is added. An unavailable or changed photo
blocks that day's attempt rather than substituting a text card.

Each photo entry contains `url`, `sha256`, and descriptive `alt` text. A post
must have exactly one of `photos` or `slides`. Photo posts send alt text to
Meta. The publisher does not automatically apply its generated-card flag to
existing listing photographs; it makes no claim about their original creation.
Nine offline tests and a separate preparation check of all 18 actual listing
JPEGs passed. No live posting test or manual dispatch was performed.


## First live post and schedule recovery — 24 December 2026
The first scheduled trigger had not started by approximately 11:14 IST. A single
manual catch-up run for the approved 24 December content completed successfully.
The [Mumbai Skyline carousel](https://www.instagram.com/p/DhUfIj9jRVS/) is verified
live; the matching Amazon URL and both required brand hashtags are present.
The 11:00 IST target now has 11:15, 11:30 and 11:45 catch-up schedule checks.
Already-attempted or published days are skipped. Failed attempts require review,
not automatic reposting. These checkpoints improve trigger redundancy but do
not guarantee GitHub will execute at an exact time.


## Upload failure recovery — 31 December 2026
Run 52972723053 downloaded the video and passed 23 tests but failed during the Instagram binary transfer, before media_publish. Its original log discarded Meta's exact response; do not claim a specific codec, token or server cause. The uploader now follows the validated Meta-returned URI and logs bounded machine error details. Diagnostic run 52975066762 uploaded and processed the same Drive video successfully without publishing (container 17914721937600138). Original attempt state is preserved.

Manual recover_upload=true is allowed only when an upload-failed record proves media_publish was not called, there is no post today on the exact Instagram account, and source hashes match the original attempt. It writes a separate recovery attempt record and never removes the original. Ambiguous attempts, existing posts and repeated recovery attempts block recovery. A submitted video is not public publishing success.

Verified recovery outcome: run 52975965261 failed during binary transfer with HTTP 400, debug type ProcessingFailedError, before media_publish. No 31 December Instagram published marker or YouTube attempt exists. The same source passed unpublished diagnostic run 52975066762, so the underlying compatibility versus transient Meta cause is unresolved. Preserve both original and recovery attempts. Do not dispatch another recovery or report publication success. YouTube is connected but this upload was not reached.
