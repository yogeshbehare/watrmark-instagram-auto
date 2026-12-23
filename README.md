# Watrmark Instagram daily publisher

This free setup combines a daily Codex content task with a GitHub Actions job.
Codex writes one dated JSON file to a public GitHub repository. The job turns
it into one JPEG post or carousel, then publishes to Watrmark's professional
Instagram account through Meta's official API. There is no Postiz subscription,
AI API charge or paid hosting in this package. GitHub's free included Actions
allowance and account limits still apply.

## Current setup status (23 December 2026)

- Public repository and publisher workflow: installed.
- Seven dated posts for 24–30 December 2026: installed.
- Codex content task: active from 31 December at 9:00 AM IST.
- Meta Instagram authorization and two GitHub Actions secrets: still required.

## What the owner needs to connect

1. Keep every access token and encryption key in **GitHub Actions secrets**,
   never in a committed file or chat message. The repository and generated
   slides are public.
2. Set Watrmark's Instagram account to **Business or Creator**. In
   [Meta for Developers](https://developers.facebook.com/apps/), create an
   app with the Instagram API using Instagram Login, connect the account you
   manage and grant `instagram_business_basic` and
   `instagram_business_content_publish`. Standard access is for the
   account you own/manage and add to the app. Follow Meta's Business Login
   instructions to exchange the authorization code for a short-lived token,
   then exchange that for a **long-lived Instagram user access token**.
   Find the Instagram professional account ID with Meta's API. Do not send
   tokens, authorization codes or the app secret in chat.
3. Set repository Actions permissions to allow workflow read/write. Under
   **Settings → Secrets and variables → Actions**, add:
   `INSTAGRAM_TOKEN_INITIAL` = the 60-day token generated in Meta's Instagram
   API dashboard; `TOKEN_ENCRYPTION_KEY` = a Fernet key. Generate the latter
   locally on macOS with:
   `openssl rand -base64 32 | tr '/+' '_-' | head -c 44; echo`.
   The publisher reads the Instagram ID from Meta and checks that the
   username is `watrmarkprintyourmark` before posting.
4. The Codex task is already set to run at 9 AM IST from 31 December. It skips
   an existing day's file and creates `content/YYYY-MM-DD.json` on later
   dates. Review the first dated JSON and run the GitHub workflow manually
   once after Meta credentials are ready.

## How it works

- GitHub Actions runs at **11:00 AM IST**, reads today's India date and skips
  the run if Meta credentials or a dated content file are missing. The schedule can run late or be
  dropped by GitHub; check Actions if a post is missing.
- The script creates 1080 × 1350 JPEGs with no copied customer imagery or
  recreated Watrmark logo. Captions append the verified Watrmark phone,
  email and website before up to five hashtags.
- The first run encrypts the access token in `token.enc`; future runs refresh
  it about weekly. The encryption key stays in GitHub Actions secrets. The
  repository is public so Meta can retrieve the generated JPEGs.
- An `attempted` marker is committed **before** calling Meta. A failed or
  interrupted run never automatically retries the same day, avoiding an
  accidental duplicate. Check Instagram and the Actions log before manually
  clearing a failed marker. A successful run writes a `published` record.
- The tool sets Meta's AI information flag for generated cards. Posts contain
  1–10 slides. Using several slides creates one carousel.

## Limits

Publishing is **not active** until the Instagram professional account,
Meta app and secrets are configured. Meta may revoke authorization; GitHub may delay
scheduled jobs. The content task requires the GitHub connector to have
write access to the repository. Instagram reach and follower growth are
not guaranteed by daily posting.
