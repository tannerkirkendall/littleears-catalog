# Little Ears catalog

The curated, public-domain library offered in the Little Ears app. `catalog.json` lists every title, each track's
archive.org URL(s), size, length and SHA-1. The app checks every downloaded file against its SHA-1.

## Adding a title
    tools/add_item.py <archive.org id> --id <stable-id> --kind story|music --ages 4+ [--tracks 1-5] --write
Then fill in anything marked `[TODO ...]`, listen to the whole recording, and set `review` to
`{"status": "approved", "by": "<name>", "date": "<yyyy-mm-dd>"}`.

## Rules
- Public domain or CC0/CC-BY only (no NC or ND). Prefer authors who died 100+ years ago.
- Every title is listened to in full before approval.
- Never reuse an `id`. To take a title down, set `"withdrawn": true`; apps remove it from phones on their next sync.
- `version` goes up on every change (the tool does this); apps ignore a catalog older than the one they have.
