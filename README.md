# Little Ears catalog

The Little Ears shop: `catalog.json` (schema 2) lists the bundles (free, or a Google Play one-time product) and the
songs and stories in them; `media/` holds the audio, the 30-second samples and the covers. The app checks every
downloaded file against its size and SHA-256.

The audio, samples and covers live in Cloudflare R2 (bucket `littleears-media`), served at
`https://media.little-ears-music.com/` (also still reachable at `media.tannerkirkendall.com`). This repo holds only the signed catalog. Upload credentials: `~/.littleears/r2-media.env`
on the Mac (Object Read & Write on that bucket only).

## Building a catalog
In the app repo: `tools/build_catalog.py spec.json MEDIA_DIR catalog.json` (one folder per title; fills in size,
SHA-256 and length, cuts the samples). Upload the media folder to R2 (same paths), check each file at the public address, then copy `catalog.json` here.

## Publishing
    tools/sign.sh          # signs catalog.json -> catalog.json.sig with ~/.littleears/catalog-signing-key.pem
    git commit -am "..." && git push
GitHub Pages serves both files at https://tannerkirkendall.github.io/littleears-catalog/. The app only accepts a
catalog whose signature checks out against the public key built into it, and whose `version` is higher than the
one it already has. Always sign after the last edit: an unsigned or stale signature is simply ignored by phones.

## Rules
- Bundles never change their `productId`. To stop selling one, set `"status": "retired"` (owners keep it);
  `"pulled"` takes its titles off phones on the next sync (content or legal problems only).
- `storeEnabled` switches the shop on or off in the app without an app update.
- `version` goes up on every change; apps ignore a catalog older than the one they have.
