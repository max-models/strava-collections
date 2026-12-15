---
title: Collection files
description: Describe a collection of activities in a YAML file.
---

A collection is a YAML file with a name, an output folder and the Strava activity IDs. The
repository's `examples/` folder has many.

```yaml
collection_name: "Taiwan"
output_dir: "site/source/"
places:
  - name: "Taipei"
    lat: 25.0330
    lon: 121.5654
  - name: "Taitung"
    lat: 22.7606
    lon: 121.1424
activity_ids:
  - "1324271479"
  - "1325123423"
```

`places` is optional. Each place is drawn as a red marker on the collection map, with its name
and coordinates in the hover tooltip.

## Map features

- A **map style** dropdown (top left) switches between outdoors, streets, light, dark,
  satellite and more.
- **Places** appear as red markers when the YAML defines them.
