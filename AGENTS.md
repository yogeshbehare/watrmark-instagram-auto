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

## Facebook sharing preference — 31 December 2026
The owner requests sharing the Instagram post to the linked Watrmarkprintyourmark Facebook Page, not uploading a separate Facebook post. Do not add or enable a separate Facebook publisher or request Page publishing tokens for that approach. The current GitHub Instagram API publisher remains unchanged. Accounts Centre sharing settings returned a page-unavailable error during review; native auto-sharing was not enabled or verified. Do not promise native Facebook auto-sharing for API-published Instagram posts.

## Active publishing mode: uploaded images and videos only

The owner confirmed on 31 December 2026: use new media added to the Watrmark Instagram Uploads Drive folder and its subfolders. Publish at most one oldest unused file per India day. If there is no unused image or video, save an intentional skipped record and post nothing for the rest of that day. Never generate cards or images or substitute catalogue assets. Do not repost a deleted Instagram post; retain all previous attempt and published records.

Supported uploads: JPEG, PNG, WebP, MOV and MP4. Images become a single image post; videos become Reels with original audio. Images are converted to RGB JPEG, resized if needed and EXIF removed; no cropping, overlays or generated elements. Crop images yourself to 4:5 through 1.91:1 before uploading. The JPEG is hosted in this public repository for Meta to fetch, so upload only approved public marketing material. Videos are transferred privately to Meta without committing the video. Carousel grouping is not automatic.

The daily GitHub workflow runs reels.py and ignores dated content JSON. It scans the upload root, Videos, Other Products and New Year Cocktail Tissues, including subfolders, in creation-time order. Original Drive IDs and source-byte hashes prevent repeats across folders and copied files. An attempted file is never automatically retried. Invalid media or missing access fails without a fallback. Empty-queue skips are expected, not publishing failures.

Required private access: enable Google Drive API, create a dedicated service account with no project roles, share the Watrmark Instagram Uploads root with that account as Viewer, and save its complete key JSON only in the GitHub Actions secret DRIVE_SERVICE_ACCOUNT_JSON. The folder IDs are configured in reels.py; DRIVE_FOLDER_ID is no longer needed. Preserve INSTAGRAM_TOKEN_INITIAL and PUBLISH_ENABLED. Private Drive access was connected on 31 December 2026 using the dedicated instagram-drive-reader service account in project watrmark-instagram-uploads. The upload root is shared as Viewer and DRIVE_SERVICE_ACCOUNT_JSON is saved in Actions secrets. Local read and video-download checks passed; canEdit and canAddChildren are false. GitHub cloud preflight run 52836981182 passed all 18 tests, private Drive listing/download and exact Instagram account checks; the publishing job was skipped intentionally. This proves connection readiness, not a live Reel publication. Recheck current access when diagnosing failures. Missing or revoked credentials stop publishing. Never paste keys into chat or commit them.

Captions remain clean, truthful, respectful and include #watrmark and #printyourmark. Do not infer product facts or Amazon links from a filename. The current runtime caption is a neutral Watrmark contact caption; product-specific captions require reviewed metadata before future support is added. No paid service is required. GitHub scheduling remains best effort. Historical instructions below do not authorize generated posts or daily content generation. Use workflow_dispatch with check_only=true for a read-only Drive download and exact Instagram account check; this never records an attempt or creates media.

# Codex handoff: Watrmark daily Instagram publisher

## Goal
Maintain a free daily Watrmark feed post or carousel at 11:00 AM Asia/Kolkata. Use the existing repository and official Meta Instagram API. Keep the Instagram account active with useful original content; do not promise reach or follower growth.

## Current state (23 December 2026)
- Keep the free 11:00 AM Asia/Kolkata schedule and existing 09:00 daily content automation, active from 31 December. Do not create a duplicate.
- Owner requested New Year cocktail-tissue posts with Amazon Buy Now links from 24 December. Only six unique New Year product posts are queued for 24–29 December, one design per day, with no repeated product promotion. Normal topic rotation resumes 30 December. The daily content automation must skip existing dated files. Product links were matched to the six live Watrmark New Year product pages.
- Watrmark Daily Publisher exists, tester invitation is accepted, and Unified Login authorization completed. Account: @watrmarkprintyourmark, ID 17841478004134304.
- The owner authorized saving the generated token directly in repository Actions secret INSTAGRAM_TOKEN_INITIAL. It has been saved; never reveal it.
- Unified Login uses graph.facebook.com and me/assigned_instagram_accounts, not the former graph.instagram.com login or refresh endpoint.
- Owner approved merging and scheduled activation on 23 December after reviewing the prepared week. PR #1 is merged, PUBLISH_ENABLED=true is saved, and the workflow is enabled. First scheduled attempt: 24 December at 11:00 IST. No live post has run yet; do not dispatch an extra manual post without authorization.
- TOKEN_ENCRYPTION_KEY and token.enc are obsolete; the system-user token stays only in GitHub Actions secrets.

## Project map
- `README.md`: setup, behavior, and limitations.
- `CODEX_DAILY_PROMPT.md`: daily content rules. Its `OWNER/REPO` placeholder means `yogeshbehare/watrmark-instagram-auto`; the existing scheduled task already has the actual repository.
- `content/YYYY-MM-DD.json`: one post's photos OR slides, caption, and up to five hashtags. Six New Year files use three approved listing photos each.
- `publisher.py`: validates content, renders JPEGs, checks the exact account, reads the token from Actions secrets, and publishes through Meta.
- `.github/workflows/daily-post.yml`: 11:00 IST scheduled publisher, also supports manual dispatch.
- `public/` and `state/`: generated public media and run-bound attempt/published markers.

## Working rules
- Never put access tokens, app secrets, passwords, encryption keys, authorization codes, or private customer assets in the public repo, issue, PR, logs, or chat. Use repository Actions secrets for runtime credentials. Do not expose the contents of `token.enc` or rotate the encryption key without planning for the stored token.
- Do not trigger a live publish until the Meta account and secrets are correctly connected. Check for an existing `state/YYYY-MM-DD.attempted.json` and the live account before any retry; a failed run could have posted despite missing the published marker.
- Keep Watrmark's official logo unchanged if the owner provides it; text cards contain no logo; approved product listing photos must remain unchanged. Avoid customer names, logos, images, or copyrighted characters without permission.
- Use "items" for multi-material capability. Do not invent prices, discounts, quantities, testimonials, or production claims. Captions should put phone, email, and website before at most five hashtags, as the script currently does.
- Review changes and validate rendering/content locally without calling the live publishing API. Report the exact blocker if Meta authentication or GitHub secret entry requires the owner's action. Never ask the owner to paste secrets into chat.

## Next task
Scheduled activation is complete. Check the first scheduled run and report actual publishing success or the exact blocker when asked. Keep the existing daily content automation. A read-only account/token check is distinct from a live posting test; report verification limits honestly.

The owner explicitly requested replacing all six New Year text-card posts with existing product photos and matching Amazon Buy Now links. The photo lists are reviewed and pinned to source checksums. Keep six unique designs on 24–29 December at 11:00 IST; do not add repeats or dispatch an extra post.

Caption rule requested by owner: natural search-relevant product wording in the opening sentence, distinct design/occasion context, matching Amazon CTA, and mandatory lowercase #watrmark and #printyourmark on every post plus up to three relevant hashtags (five total). Apply to queued and future content; do not promise rankings.

Standing owner requirement: always review caption wording against applicable
current Meta/Instagram policies before queueing it. Follow the mandatory Meta
policy review section of CODEX_DAILY_PROMPT.md. Use verified claims, clear buying
links and natural relevant hashtags. Do not claim Meta pre-approval, guaranteed
policy acceptance, rankings or reach. Keep both required brand hashtags. No
paid promotion or ad spend is authorized by this caption wording requirement.


## Respectful language — standing owner requirement
All public captions, hashtags, alt text, on-image wording and video scripts must use clean, respectful, inclusive language. Never use profanity, slurs, insults, sexual innuendo, degrading jokes, stereotypes, or mockery of religious beliefs, traditions, caste, ethnicity, nationality, gender, disability or other identities. Keep content focused on Watrmark products, practical styling and warm celebration. Do not use political or religious controversy as an engagement hook, imply one belief or community is superior, or disparage people or competitors. Mention cultural or religious occasions only with neutral, respectful and factually accurate wording. Review context, double meanings, slang, humour and translations before queueing. If a phrase may reasonably offend or its cultural meaning is uncertain, rewrite it neutrally or omit it; skip and report if the uncertainty cannot be resolved. This review applies alongside the Meta policy rules and mandatory brand hashtags, and is not a guarantee that every audience member will react identically.


## Verified publishing recovery — 24 December 2026
The enabled 11:00 IST cron had produced no run by approximately 11:14 IST.
After the owner asked why nothing was posted, today's already-approved post
was dispatched once as recovery following profile and state checks.
Run 51520343117 succeeded and saved media ID 18150572896504856.
Live post verified: https://www.instagram.com/p/DhUfIj9jRVS/
The matching Amazon URL and #watrmark #printyourmark were confirmed in its caption.
Keep today's attempted and published markers. Do not retry it.
The daily schedule retains the 11:00 target and adds 11:15, 11:30 and 11:45 IST
catch-up checks. Those skip any already-attempted day, even a failed attempt;
they are backup triggers, not blind publishing retries. GitHub timing remains
best effort. Diagnose future delays from actual run/state evidence.


## Upload failure recovery — 31 December 2026
Run 52972723053 downloaded the video and passed 23 tests but failed during the Instagram binary transfer, before media_publish. Its original log discarded Meta's exact response; do not claim a specific codec, token or server cause. The uploader now follows the validated Meta-returned URI and logs bounded machine error details. Diagnostic run 52975066762 uploaded and processed the same Drive video successfully without publishing (container 17914721937600138). Original attempt state is preserved.

Manual recover_upload=true is allowed only when an upload-failed record proves media_publish was not called, there is no post today on the exact Instagram account, and source hashes match the original attempt. It writes a separate recovery attempt record and never removes the original. Ambiguous attempts, existing posts and repeated recovery attempts block recovery. A submitted video is not public publishing success.

Verified recovery outcome: run 52975965261 failed during binary transfer with HTTP 400, debug type ProcessingFailedError, before media_publish. No 31 December Instagram published marker or YouTube attempt exists. The same source passed unpublished diagnostic run 52975066762, so the underlying compatibility versus transient Meta cause is unresolved. Preserve both original and recovery attempts. Do not dispatch another recovery or report publication success. YouTube is connected but this upload was not reached.
