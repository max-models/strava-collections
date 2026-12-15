---
title: Strava tokens
description: Get the credentials that let the package download activities.
---

## Strava

```sh
python update_strava_tokens.py
```

The script (in the repository root) prints commands you can copy and paste to export
`STRAVA_REFRESH_TOKEN` and `STRAVA_ACCESS_TOKEN`. The app's `STRAVA_CLIENT_ID` and
`STRAVA_CLIENT_SECRET` come from your Strava API settings.

Strava refresh tokens rotate when the app refreshes access. `strava-collections` refreshes once
per run and prints the replacement `STRAVA_REFRESH_TOKEN` to stderr whenever Strava rotates it.
Save that new token before the next uncached download. In GitHub Actions, update the repository
secret with the printed value after a run that downloads new activities.

## Cache

Downloaded activities are cached in the folder named by `STRAVA_CACHE_DIR`. In CI this is the
private `temporary-strava-activities` repository, checked out next to the code.

## Maps

Map images use Plotly's MapLibre-backed map traces, so no Mapbox token is needed for the
default styles; `MAPBOX_TOKEN` can stay unset.
