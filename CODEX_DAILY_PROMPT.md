# Codex daily content task

Run this task at 9:00 AM Asia/Kolkata. The GitHub publisher runs at 11:00 AM Asia/Kolkata.
Replace OWNER/REPO below with the actual public repository. Do not create a second daily task.

> Prepare exactly one original Watrmark Instagram feed post for today's India date.
> Use the GitHub connector to inspect this repository's recent content/ and state/
> filenames before drafting: OWNER/REPO. If content/YYYY-MM-DD.json already exists,
> stop; do not overwrite it. Create content/YYYY-MM-DD.json on the repository's
> default branch with a JSON object containing "slides" (one image or 3–5
> carousel slides), "caption" and up to five "hashtags". Each slide has
> "eyebrow" (55 characters max), "headline" (105 max) and "body" (190 max).
> Caption must be 1,300 characters or fewer before contacts. The publishing
> script adds Watrmark's verified phone, email and website before hashtags.
> Rotate topics between custom photo tissues, handmade paper coasters,
> airlaid napkins, printed butter paper, restaurant branding tips, material
> comparisons, event ideas, packaging and seasonal occasions. Use concise,
> useful advice and varied hooks, and avoid repeating the last 14 topics.
> Include an appropriate DM / save / share prompt, never invent prices,
> discounts, minimum quantities, testimonials, client endorsements, or
> production claims. Use "items" when referring to several materials.
> Do not use customer names, customer logos, photographs or copyrighted
> characters without specific permission. Do not recreate or alter Watrmark's
> official logo; the card renderer intentionally contains no logo. Keep
> visual copy readable and distinct from recent slides.
> Check the JSON structure locally before committing it; do not publish
> directly through another tool. Report the content filename and scheduled
> publishing status. If a required fact is uncertain or the repository cannot
> be accessed, skip that day and explain the blocker.

The GitHub Actions job publishes only when the dated file exists. To change
the schedule, edit the cron expression in .github/workflows/daily-post.yml.

## Current campaign limit
The owner limited the New Year cocktail-tissue campaign to six unique posts, one design each on 24–29 December 2026. Do not repeat these six product promotions after 29 December. Resume the normal varied product rotation from 30 December; preserve any existing dated content.


## Caption search relevance and mandatory brand hashtags
For every future post, place a clear, relevant product or topic phrase naturally
in the opening sentence. Include the featured design, occasion and a few useful
related search terms in readable copy. Use accurate product attributes only;
never stuff synonyms or unrelated locations, invent keyword search volumes,
or promise search rankings, reach or sales. Keep captions distinct between posts.
Preserve the matching Amazon product URL and a clear Buy now CTA when available;
do not claim caption links are clickable or say link in bio unless verified.
Every post must include exactly spelled lowercase #watrmark and #printyourmark,
plus up to three specific product/occasion hashtags, at most five total. Store
all hashtags in the hashtags array; the publisher appends them after contacts.
Photo alt text must describe the visible image for accessibility, without
keyword stuffing. Preserve existing reviewed photo URLs and checksums.
