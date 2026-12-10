# Music

Music is optional. Every track must have a JSON license sidecar before the pipeline will use it.

For a track named `bed.mp3`, create either `bed.mp3.license.json` or `bed.license.json`:

```json
{
  "title": "Track title",
  "creator": "Creator or library",
  "creator_url": "https://source.example/creator",
  "source_url": "https://source.example/track",
  "license_name": "Exact license or purchase grant",
  "license_url": "https://source.example/license",
  "acquired_at_utc": "2026-08-21T00:00:00Z",
  "notes": "Invoice, account, attribution, territory, and platform restrictions"
}
```

A file without a sidecar is skipped. Keep invoices or downloaded license text in your internal rights system as well.
