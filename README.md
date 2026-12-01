# Little Ears catalog

The curated, public-domain library offered in the Little Ears app. `catalog.json` lists every title, each track's
archive.org URL(s), size, length and SHA-1. The app checks every downloaded file against its SHA-1.

## Adding a title
    tools/add_item.py <archive.org id> --id <stable-id> --kind story|music --ages 4+ [--tracks 1-5] --write
Then fill in anything marked `[TODO ...]`, listen to the whole recording, and set `review` to
`{"status": "approved", "by": "<name>", "date": "<yyyy-mm-dd>"}`.

## Publishing
    tools/sign.sh          # signs catalog.json -> catalog.json.sig with ~/.littleears/catalog-signing-key.pem
    git commit -am "..." && git push
GitHub Pages serves both files at https://tannerkirkendall.github.io/littleears-catalog/. The app only accepts a
catalog whose signature checks out against the public key built into it, and whose `version` is higher than the
one it already has. Always sign after the last edit: an unsigned or stale signature is simply ignored by phones.

## Rules
- Public domain or CC0/CC-BY only (no NC or ND). Prefer authors who died 100+ years ago.
- Every title is listened to in full before approval.
- Never reuse an `id`. To take a title down, set `"withdrawn": true`; apps remove it from phones on their next sync.
- `version` goes up on every change (the tool does this); apps ignore a catalog older than the one they have.
