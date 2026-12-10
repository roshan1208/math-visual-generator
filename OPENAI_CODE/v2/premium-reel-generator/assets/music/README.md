# Licensed music folder

Studio mode intentionally refuses to publish with an unknown or undocumented music track.
Place a legally usable audio file here and add a JSON sidecar beside it.

For `track.mp3`, use either `track.mp3.license.json` or `track.license.json`:

```json
{
  "source": "Name of library or creator",
  "source_url": "Page from which the file was obtained",
  "license": "Exact license or permission",
  "retrieved_at": "2026-08-22",
  "commercial_use": true,
  "attribution_required": false,
  "attribution_text": ""
}
```

The pipeline checks that the sidecar exists. The human approver remains responsible for
confirming that the rights are suitable for the intended platform, territory, and client.
