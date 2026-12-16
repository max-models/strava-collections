---
title: Installation
description: Install Strava collections.
---

Install the package into a project or an existing environment with uv:

```sh
uv add git+https://github.com/max-models/strava-collections
# or, in an existing environment
uv pip install git+https://github.com/max-models/strava-collections
```

To work on the code, clone the repository and run `uv sync --extra dev`; then `uv run pytest`
runs the tests.

Building the site also needs Node.js 22.23.4 or newer; see [the site](/strava-collections/docs/guides/site/).

Next: [get the Strava tokens](/strava-collections/docs/getting-started/tokens/).
