## Active publishing mode from 31 December 2026 (supersedes image instructions below)

GitHub Actions runs reels.py at 11 AM IST with existing catch-up checks. Only upload approved, rights-cleared, Instagram-ready MOV or MP4 files directly into the Videos folder. Original bytes including audio go to Meta. One oldest unused file per day, no images or generated fallback. No daily content JSON required. The caption is fixed in reels.py. Never retry an attempted upload without checking Instagram. File IDs and bytes are tracked via hashes from activation onward.

Enable Google Drive API in a Google Cloud project. Create a dedicated service account with no project roles and share only the Videos folder with its email as Viewer. Set repository Actions secrets DRIVE_FOLDER_ID (folder ID only) and DRIVE_SERVICE_ACCOUNT_JSON (entire private key JSON). Never commit these values. Keep INSTAGRAM_TOKEN_INITIAL and PUBLISH_ENABLED as configured. Missing credentials stop publishing. No public sharing needed.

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
