---
title: Command line
description: Build collections from activity IDs or YAML files.
---

With activity IDs:

```sh
strava-collections 1324271479 1325123423 1326744150 -c "Taiwan"
```

With a YAML file, which is what the CI does:

```sh
strava-collections -i examples/taiwan.yml
strava-collections -i 'examples/*.yml'
```

The site is written to `site/` by default; `-o/--output` picks another folder.
`--livetrack livetrack.yaml` adds the live-tracking banner described in the file.
