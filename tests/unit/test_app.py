from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

import strava_collections.activity as activity_module
from strava_collections.activity import StravaActivity
from strava_collections.astro_page import markdown_to_body_html, render_collection_page
from strava_collections.collection import (
    PLACE_MARKER_SIZE,
    StravaCollection,
)
from strava_collections.main import elevation_extension_for_backend, main
from strava_collections.site_sync import sync_collections
from strava_collections.site_template import build_site_paths, ensure_site_template
from strava_collections.utils import build_maxplotlib_elevation_canvas


def test_main_uses_plotly_html_for_yaml_input(monkeypatch, tmp_path):
    yaml_path = tmp_path / "taiwan.yml"
    legacy_markdown = tmp_path / "collection-taiwan.md"
    legacy_markdown.write_text("old", encoding="utf-8")
    yaml_path.write_text(
        "\n".join(
            [
                'collection_name: "Taiwan"',
                f'output_dir: "{tmp_path.as_posix()}"',
                "activity_ids:",
                '  - "123"',
            ]
        ),
        encoding="utf-8",
    )

    calls = {}

    class FakeActivity:
        activity_id = 123

        def plot_elevation(self, filepath, **kwargs):
            calls.setdefault("activity_plot_elevation", []).append((filepath, kwargs))

    class FakeCollection:
        def __init__(self, name, activities, **kwargs):
            force_update = kwargs.get("force_update", False)
            calls["name"] = name
            calls["activities"] = activities
            calls["force_update"] = force_update
            self.activities = [FakeActivity()]

        def generate_gpx_assets(self, output_dir, **kwargs):
            return None

        def plot_map(self, filepath, **kwargs):
            calls.setdefault("plot_map", []).append((filepath, kwargs))

        def plot_elevation(self, filepath, **kwargs):
            calls["plot_elevation"] = (filepath, kwargs)

        def generate_astro(self, filepath, **kwargs):
            calls["generate_astro"] = (filepath, kwargs)

        def generate_activity_astro_pages(self, output_dir, **kwargs):
            calls["generate_activity_astro_pages"] = (output_dir, kwargs)

    monkeypatch.setattr("strava_collections.main.StravaCollection", FakeCollection)
    monkeypatch.setattr("strava_collections.collection.mapbox_token", "test-token")
    monkeypatch.setattr(
        "sys.argv",
        ["strava-collections", "-i", str(yaml_path)],
    )

    main()

    assert calls["activity_plot_elevation"][0][0].endswith("activity-123.html")
    assert calls["activity_plot_elevation"][0][1]["backend"] == "plotly"
    assert calls["plot_elevation"][0].endswith("collection-taiwan-elev.html")
    assert calls["plot_elevation"][1]["backend"] == "plotly"
    assert calls["generate_astro"][1]["elevfig_name"] == "collection-taiwan-elev.html"
    assert calls["generate_astro"][0].endswith("collection-taiwan.astro")
    assert calls["generate_astro"][1]["include_activity_elevation"] is True
    assert calls["generate_astro"][1]["activity_elevation_extension"] == "html"
    assert not legacy_markdown.exists()


def test_main_generates_map_assets_without_mapbox_token(monkeypatch, tmp_path):
    yaml_path = tmp_path / "taiwan.yml"
    yaml_path.write_text(
        "\n".join(
            [
                'collection_name: "Taiwan"',
                f'output_dir: "{tmp_path.as_posix()}"',
                "activity_ids:",
                '  - "123"',
            ]
        ),
        encoding="utf-8",
    )

    calls = {}

    class FakeActivity:
        activity_id = 123

        def plot_elevation(self, filepath, **kwargs):
            calls.setdefault("activity_plot_elevation", []).append((filepath, kwargs))

    class FakeCollection:
        def __init__(self, name, activities, **kwargs):
            force_update = kwargs.get("force_update", False)
            print(force_update)
            self.activities = [FakeActivity()]

        def generate_gpx_assets(self, output_dir, **kwargs):
            return None

        def plot_map(self, filepath, **kwargs):
            calls.setdefault("plot_map", []).append((filepath, kwargs))

        def plot_elevation(self, filepath, **kwargs):
            calls["plot_elevation"] = (filepath, kwargs)

        def generate_astro(self, filepath, **kwargs):
            calls["generate_astro"] = (filepath, kwargs)

        def generate_activity_astro_pages(self, output_dir, **kwargs):
            calls["generate_activity_astro_pages"] = (output_dir, kwargs)

    monkeypatch.setattr("strava_collections.main.StravaCollection", FakeCollection)
    monkeypatch.setattr("strava_collections.collection.mapbox_token", None)
    monkeypatch.setattr(
        "sys.argv",
        ["strava-collections", "-i", str(yaml_path)],
    )

    main()

    assert len(calls["plot_map"]) == 3
    assert calls["plot_map"][0][0].endswith("collection-taiwan-map-fullscreen.html")
    assert calls["plot_map"][1][0].endswith("collection-taiwan-map.png")
    assert calls["plot_elevation"][0].endswith("collection-taiwan-elev.html")
    assert calls["generate_astro"][0].endswith("collection-taiwan.astro")


def test_main_accepts_multiple_yaml_inputs(monkeypatch, tmp_path):
    yaml_paths = []
    for name, activity_id in (("Taiwan", "123"), ("Japan", "456")):
        yaml_path = tmp_path / f"{name.lower()}.yml"
        yaml_path.write_text(
            "\n".join(
                [
                    f'collection_name: "{name}"',
                    f'output_dir: "{tmp_path.as_posix()}"',
                    "activity_ids:",
                    f'  - "{activity_id}"',
                ]
            ),
            encoding="utf-8",
        )
        yaml_paths.append(yaml_path)

    calls = {"collections": [], "generate_astro": []}

    class FakeActivity:
        def __init__(self, activity_id):
            self.activity_id = activity_id

        def plot_elevation(self, filepath, **kwargs):
            calls.setdefault("activity_plot_elevation", []).append((filepath, kwargs))

    class FakeCollection:
        def __init__(self, name, activities, **kwargs):
            force_update = kwargs.get("force_update", False)
            calls["collections"].append((name, activities, force_update))
            # activities is now a list of dicts with 'strava_id' key
            self.activities = [FakeActivity(activities[0]["strava_id"][0])]

        def generate_gpx_assets(self, output_dir, **kwargs):
            return None

        def plot_map(self, filepath, **kwargs):
            calls.setdefault("plot_map", []).append((filepath, kwargs))

        def plot_elevation(self, filepath, **kwargs):
            calls.setdefault("plot_elevation", []).append((filepath, kwargs))

        def generate_astro(self, filepath, **kwargs):
            calls["generate_astro"].append((filepath, kwargs))

        def generate_activity_astro_pages(self, output_dir, **kwargs):
            pass

    monkeypatch.setattr("strava_collections.main.StravaCollection", FakeCollection)
    monkeypatch.setattr("strava_collections.collection.mapbox_token", "test-token")
    monkeypatch.setattr(
        "sys.argv",
        [
            "strava-collections",
            "-i",
            str(yaml_paths[0]),
            str(yaml_paths[1]),
        ],
    )

    main()

    assert calls["collections"] == [
        ("Taiwan", [{"strava_id": (123, False)}], False),
        ("Japan", [{"strava_id": (456, False)}], False),
    ]
    assert calls["generate_astro"][0][0].endswith("collection-taiwan.astro")
    assert calls["generate_astro"][1][0].endswith("collection-japan.astro")


def test_main_defaults_to_site_output(monkeypatch, tmp_path, capsys):
    calls = {"sync_site": []}

    class FakeActivity:
        activity_id = 123

        def plot_elevation(self, filepath, **kwargs):
            return None

    class FakeCollection:
        def __init__(self, name, activities, **kwargs):
            force_update = kwargs.get("force_update", False)
            print(force_update)
            self.activities = [FakeActivity()]

        def generate_gpx_assets(self, output_dir, **kwargs):
            return None

        def plot_map(self, filepath, **kwargs):
            return None

        def plot_elevation(self, filepath, **kwargs):
            return None

        def generate_astro(self, filepath, **kwargs):
            Path(filepath).write_text("---\n", encoding="utf-8")

        def generate_activity_astro_pages(self, output_dir, **kwargs):
            pass

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("strava_collections.main.StravaCollection", FakeCollection)
    monkeypatch.setattr("strava_collections.collection.mapbox_token", "test-token")
    monkeypatch.setattr(
        "strava_collections.main.sync_site",
        lambda site_root: calls["sync_site"].append(Path(site_root)),
    )
    monkeypatch.setattr(
        "sys.argv",
        ["strava-collections", "123", "-c", "Taiwan"],
    )

    main()
    stdout = capsys.readouterr().out

    site_root = (tmp_path / "site").resolve()
    assert (site_root / "astro" / "package.json").exists()
    assert (site_root / "source" / "collection-taiwan.astro").exists()
    assert calls["sync_site"] == [site_root]
    assert f"Standalone site ready at: {site_root}" in stdout


def test_main_output_scaffolds_site_template(monkeypatch, tmp_path, capsys):
    yaml_path = tmp_path / "taiwan.yml"
    yaml_path.write_text(
        "\n".join(
            [
                'collection_name: "Taiwan"',
                'output_dir: "ignored-by-output-flag"',
                "activity_ids:",
                '  - "123"',
            ]
        ),
        encoding="utf-8",
    )

    calls = {"sync_site": []}

    class FakeActivity:
        activity_id = 123

        def plot_elevation(self, filepath, **kwargs):
            return None

    class FakeCollection:
        def __init__(self, name, activities, **kwargs):
            force_update = kwargs.get("force_update", False)
            print(force_update)
            self.activities = [FakeActivity()]

        def generate_gpx_assets(self, output_dir, **kwargs):
            return None

        def plot_map(self, filepath, **kwargs):
            return None

        def plot_elevation(self, filepath, **kwargs):
            return None

        def generate_astro(self, filepath, **kwargs):
            Path(filepath).write_text("---\n", encoding="utf-8")

        def generate_activity_astro_pages(self, output_dir, **kwargs):
            pass

    monkeypatch.setattr("strava_collections.main.StravaCollection", FakeCollection)
    monkeypatch.setattr("strava_collections.collection.mapbox_token", "test-token")
    monkeypatch.setattr(
        "strava_collections.main.sync_site",
        lambda site_root: calls["sync_site"].append(Path(site_root)),
    )
    monkeypatch.setattr(
        "sys.argv",
        ["strava-collections", "-i", str(yaml_path), "-o", str(tmp_path / "site")],
    )

    main()
    stdout = capsys.readouterr().out

    site_root = tmp_path / "site"
    assert (site_root / "astro" / "package.json").exists()
    assert (site_root / "source" / "collection-taiwan.astro").exists()
    assert calls["sync_site"] == [site_root.resolve()]
    assert f"Standalone site ready at: {site_root.resolve()}" in stdout
    assert f"  cd {site_root.resolve() / 'astro'}" in stdout
    assert "  npm ci" in stdout
    assert "  npm run dev" in stdout
    assert "  npm run build:from-generated" in stdout


def test_main_output_generates_yaml_map_assets_without_mapbox_token(
    monkeypatch, tmp_path
):
    legacy_output = tmp_path / "legacy-source"
    legacy_static = legacy_output / "_static"
    legacy_static.mkdir(parents=True)
    for suffix in ("map.html", "map.png", "map-thick.png"):
        (legacy_static / f"collection-taiwan-{suffix}").write_text(
            suffix,
            encoding="utf-8",
        )

    yaml_path = tmp_path / "taiwan.yml"
    yaml_path.write_text(
        "\n".join(
            [
                'collection_name: "Taiwan"',
                f'output_dir: "{legacy_output.as_posix()}"',
                "activity_ids:",
                '  - "123"',
            ]
        ),
        encoding="utf-8",
    )

    class FakeActivity:
        activity_id = 123

        def plot_elevation(self, filepath, **kwargs):
            return None

    class FakeCollection:
        def __init__(self, name, activities, **kwargs):
            force_update = kwargs.get("force_update", False)
            print(force_update)
            self.activities = [FakeActivity()]

        def generate_gpx_assets(self, output_dir, **kwargs):
            return None

        def plot_map(self, filepath, **kwargs):
            Path(filepath).write_text(Path(filepath).name, encoding="utf-8")

        def plot_elevation(self, filepath, **kwargs):
            return None

        def generate_astro(self, filepath, **kwargs):
            Path(filepath).write_text("---\n", encoding="utf-8")

        def generate_activity_astro_pages(self, output_dir, **kwargs):
            pass

    monkeypatch.setattr("strava_collections.main.StravaCollection", FakeCollection)
    monkeypatch.setattr("strava_collections.collection.mapbox_token", None)
    monkeypatch.setattr("strava_collections.main.sync_site", lambda site_root: None)
    monkeypatch.setattr(
        "sys.argv",
        ["strava-collections", "-i", str(yaml_path), "-o", str(tmp_path / "site")],
    )

    main()

    generated_static = tmp_path / "site" / "source" / "_static"
    assert (generated_static / "collection-taiwan-map.png").read_text(
        encoding="utf-8"
    ) == "collection-taiwan-map.png"
    assert (generated_static / "collection-taiwan-map-thick.png").read_text(
        encoding="utf-8"
    ) == "collection-taiwan-map-thick.png"


def test_main_expands_globbed_yaml_inputs(monkeypatch, tmp_path):
    for name, activity_id in (("Taiwan", "123"), ("Japan", "456")):
        (tmp_path / f"{name.lower()}.yml").write_text(
            "\n".join(
                [
                    f'collection_name: "{name}"',
                    f'output_dir: "{tmp_path.as_posix()}"',
                    "activity_ids:",
                    f'  - "{activity_id}"',
                ]
            ),
            encoding="utf-8",
        )

    seen_names = []

    class FakeActivity:
        def __init__(self, activity_id):
            self.activity_id = activity_id

        def plot_elevation(self, filepath, **kwargs):
            return None

    class FakeCollection:
        def __init__(self, name, activities, **kwargs):
            force_update = kwargs.get("force_update", False)
            print(force_update)
            seen_names.append(name)
            self.activities = [FakeActivity(activities[0]["strava_id"][0])]

        def generate_gpx_assets(self, output_dir, **kwargs):
            return None

        def plot_map(self, filepath, **kwargs):
            return None

        def plot_elevation(self, filepath, **kwargs):
            return None

        def generate_astro(self, filepath, **kwargs):
            return None

        def generate_activity_astro_pages(self, output_dir, **kwargs):
            pass

    monkeypatch.setattr("strava_collections.main.StravaCollection", FakeCollection)
    monkeypatch.setattr("strava_collections.collection.mapbox_token", "test-token")
    monkeypatch.setattr(
        "sys.argv",
        ["strava-collections", "-i", str(tmp_path / "*.yml")],
    )

    main()

    assert seen_names == ["Japan", "Taiwan"]


def test_ensure_site_template_copies_astro_app(tmp_path):
    paths = ensure_site_template(tmp_path / "site")

    assert (paths.astro_dir / "package.json").exists()
    assert (paths.astro_dir / "src" / "pages" / "index.astro").exists()
    assert (paths.astro_dir / "src" / "scripts" / "live-tracking.ts").exists()
    assert paths.manifest_path.exists()
    assert paths.source_dir.exists()


def test_live_tracking_page_uses_runtime_refresh_script(tmp_path):
    paths = ensure_site_template(tmp_path / "site")

    live_tracking_page = (
        paths.astro_dir / "src" / "pages" / "experimental-live-tracking.astro"
    ).read_text(encoding="utf-8")

    assert (
        'import { setupLiveTrackingPage } from "../scripts/live-tracking";'
        in live_tracking_page
    )
    assert 'id="live-tracking-config"' in live_tracking_page
    assert 'id="refresh-status"' in live_tracking_page


def test_activity_summary_uses_web_plotting_placeholder():
    activity = StravaActivity.__new__(StravaActivity)
    activity._activity_id = 1324271479
    activity._activity = SimpleNamespace(
        name="Day 1",
        start_date_local=datetime(2025, 1, 1),
        distance=1000.0,
        total_elevation_gain=50.0,
        elapsed_time=3600,
        moving_time=3600,
        description="",
        map=SimpleNamespace(polyline="u{~vGvswfC?h@"),
    )
    activity._photos = []

    markdown = activity.generate_markdown_summary(include_elevation=True)

    assert 'class="activity-elevation-canvas"' in markdown
    assert 'data-activity-id="1324271479"' in markdown
    assert "<iframe " not in markdown


def test_activity_summary_gallery_images_keep_lightbox_class_and_accessibility():
    activity = StravaActivity.__new__(StravaActivity)
    activity._activity_id = 1324271479
    activity._activity = SimpleNamespace(
        name="Day 1",
        start_date_local=datetime(2025, 1, 1),
        distance=1000.0,
        total_elevation_gain=50.0,
        elapsed_time=3600,
        moving_time=3600,
        description="",
        map=SimpleNamespace(polyline="u{~vGvswfC?h@"),
    )
    activity._photos = [{"urls": {"500": "https://example.com/photo.jpg"}}]

    markdown = activity.generate_markdown_summary(include_elevation=False)

    assert (
        '<h2 class="description-title">'
        '<a href="/activities/1324271479/">Day 1</a></h2>' in markdown
    )
    assert 'class="lightbox-trigger"' in markdown
    assert 'loading="lazy"' in markdown
    assert 'decoding="async"' in markdown
    assert 'alt="Day 1 photo 1"' in markdown
    assert 'data-activity-id="1324271479"' in markdown


def test_activity_download_reuses_rotated_refresh_token(monkeypatch, tmp_path, capsys):
    activity_module._reset_auth_state_for_testing()

    calls = {"refresh_tokens": [], "stream_ids": [], "activity_ids": []}

    class FakeClient:
        def refresh_access_token(self, client_id, client_secret, refresh_token):
            calls["refresh_tokens"].append(refresh_token)
            assert client_id == "client-id"
            assert client_secret == "client-secret"
            return {
                "access_token": "access-token",
                "refresh_token": "rotated-refresh-token",
            }

        def get_activity_streams(self, activity_id):
            calls["stream_ids"].append(activity_id)
            return {
                "distance": SimpleNamespace(data=[0.0]),
                "altitude": SimpleNamespace(data=[0.0]),
            }

        def get_activity(self, activity_id):
            calls["activity_ids"].append(activity_id)
            return SimpleNamespace(
                id=activity_id,
                name=f"Activity {activity_id}",
                map=SimpleNamespace(polyline=""),
                description="",
                start_date_local=datetime(2025, 1, 1),
                distance=0.0,
                total_elevation_gain=0.0,
                elapsed_time=0,
            )

    monkeypatch.setattr(activity_module, "CACHE_PATH", str(tmp_path))
    monkeypatch.setattr(activity_module, "Client", FakeClient)
    monkeypatch.setattr(
        activity_module, "get_activity_photos_from_web", lambda *args, **kwargs: []
    )
    monkeypatch.setattr(
        activity_module.StravaActivity, "dump", lambda self, filepath: None
    )
    monkeypatch.setenv("STRAVA_CLIENT_ID", "client-id")
    monkeypatch.setenv("STRAVA_CLIENT_SECRET", "client-secret")
    monkeypatch.setenv("STRAVA_REFRESH_TOKEN", "original-refresh-token")

    StravaActivity(123, force_update=True)
    StravaActivity(456, force_update=True)

    captured = capsys.readouterr()
    assert calls["refresh_tokens"] == ["original-refresh-token"]
    assert calls["stream_ids"] == [123, 456]
    assert calls["activity_ids"] == [123, 456]
    assert 'export STRAVA_REFRESH_TOKEN="rotated-refresh-token"' in captured.err

    activity_module._reset_auth_state_for_testing()


def test_get_authenticated_client_requires_refresh_token(monkeypatch):
    activity_module._reset_auth_state_for_testing()
    monkeypatch.setenv("STRAVA_CLIENT_ID", "client-id")
    monkeypatch.setenv("STRAVA_CLIENT_SECRET", "client-secret")
    monkeypatch.delenv("STRAVA_REFRESH_TOKEN", raising=False)

    with pytest.raises(RuntimeError, match="STRAVA_REFRESH_TOKEN"):
        activity_module.get_authenticated_client()

    activity_module._reset_auth_state_for_testing()


def test_collection_generate_astro_writes_astro_page(tmp_path):
    collection = StravaCollection.__new__(StravaCollection)
    collection._name = "Taiwan"
    collection._description = None
    collection._activities = []
    collection._activity_defs = []
    collection._route_gpx_file = None
    collection._garmin_livetrack_url = None
    collection._places = []
    collection._total_distance = 0.0
    collection._total_elevation_gain = 0.0
    collection._total_moving_time = 0.0
    static_dir = tmp_path / "_static"
    static_dir.mkdir()
    for asset_name in ("collection-taiwan-map.html", "collection-taiwan-elev.html"):
        (static_dir / asset_name).write_text(
            """
<html>
  <body>
    <div id="plot" class="plotly-graph-div"></div>
    <script>Plotly.newPlot("plot", [], {});</script>
  </body>
</html>
""".strip(),
            encoding="utf-8",
        )

    output_path = tmp_path / "collection-taiwan.astro"
    collection.generate_astro(
        filepath=str(output_path),
        mapfig_name="collection-taiwan-map.html",
        elevfig_name="collection-taiwan-elev.html",
    )

    astro_page = output_path.read_text(encoding="utf-8")

    assert "CollectionPage.astro" in astro_page
    assert 'const title = "Taiwan";' in astro_page
    assert "import Map from" in astro_page
    assert "import ElevationChart from" in astro_page
    assert "import { loadStravaRouteData" in astro_page
    assert "const trackerPayload =" in astro_page
    assert "const collectionElevationData =" in astro_page
    assert (
        "<Map payload={trackerPayload} fullscreenUrl={fullscreenMapUrl} />"
        in astro_page
    )
    assert (
        '<ElevationChart id="collection-elevation" data={collectionElevationData} height={200} />'
        in astro_page
    )
    assert "bodyHtml" not in astro_page
    assert "<CollectionPage title={title} headings={headings}>" in astro_page
    assert (
        "<iframe src={`${base}_static/collection-taiwan-elev.html`}" not in astro_page
    )


def test_markdown_to_body_html_keeps_local_plotly_assets_as_iframes(tmp_path):
    static_dir = tmp_path / "_static"
    static_dir.mkdir(parents=True)
    (static_dir / "activity-123.html").write_text(
        """
<html>
  <head><meta charset="utf-8" /></head>
  <body>
    <div>
      <script>window.PlotlyConfig = {MathJaxConfig: 'local'};</script>
      <script charset="utf-8" src="https://cdn.plot.ly/plotly-3.4.0.min.js" integrity="sha256-KEmPoupLpFyGMyGAiOsiNDbKDKAvxXAn/W+oQa0ZAfk=" crossorigin="anonymous"></script>
      <div id="plot-123" class="plotly-graph-div" style="height:200px; width:100%;"></div>
      <script>Plotly.newPlot("plot-123", [], {});</script>
    </div>
  </body>
</html>
""".strip(),
        encoding="utf-8",
    )

    markdown = """# Taiwan

<div style="position: relative; width: 100%; height: 220px; aspect-ratio: 3 / 1;">
  <iframe src="/_static/activity-123.html" style="width:100%; height:100%; border:none; border-radius: 12px;"></iframe>
</div>
"""

    converted = markdown_to_body_html(markdown, asset_dir=static_dir)

    assert '<iframe src="/_static/activity-123.html"' in converted
    assert 'class="plotly-embed plotly-embed--chart"' not in converted
    assert 'id="plot-123"' not in converted
    assert 'Plotly.newPlot("plot-123", [], {});' not in converted
    assert "cdn.plot.ly" not in converted
    assert "window.PlotlyConfig" not in converted


def test_markdown_to_body_html_promotes_description_titles_to_headings(tmp_path):
    converted = markdown_to_body_html(
        """
# Berlin to Tarifa

<div class="description-box">
<div class="description-title">To Dresden 🚴🇪🇺🇨🇿🇩🇪</div>
</div>
""".strip(),
        asset_dir=tmp_path / "_static",
    )

    assert '<h2 class="description-title">To Dresden 🚴🇪🇺🇨🇿🇩🇪</h2>' in converted
    assert '<div class="description-title">To Dresden 🚴🇪🇺🇨🇿🇩🇪</div>' not in converted


def test_render_collection_page_keeps_plotly_scripts_inline():
    page = render_collection_page(
        title="Taiwan",
        body_html="""
<div class="plotly-embed plotly-embed--chart">
  <div id="plot-123" class="plotly-graph-div"></div>
  <script>Plotly.newPlot("plot-123", [], {});</script>
</div>
""".strip(),
    )

    assert '<script is:inline>Plotly.newPlot("plot-123", [], {});</script>' in page
    assert "<script>Plotly.newPlot" not in page


def test_render_collection_page_extracts_heading_links():
    page = render_collection_page(
        title="Taiwan",
        body_html="""
<h1>Taiwan</h1>
<h2>Day 1: Taipei</h2>
<h2>Day 2: Yilan</h2>
<h3>Climb</h3>
""".strip(),
    )

    assert '"title": "Day 1: Taipei"' in page
    assert '"slug": "day-1-taipei"' in page
    assert '"level": 2' in page
    assert '<h2 id="day-1-taipei">Day 1: Taipei</h2>' in page
    assert '<h3 id="climb">Climb</h3>' in page


def test_render_collection_page_extracts_promoted_description_titles():
    page = render_collection_page(
        title="Berlin to Tarifa",
        body_html="""
<h1>Berlin to Tarifa</h1>
<div class="description-box">
  <h2 class="description-title">To Dresden 🚴🇪🇺🇨🇿🇩🇪</h2>
</div>
""".strip(),
    )

    assert "To Dresden" in page
    assert '"slug": "to-dresden"' in page
    assert (
        '<h2 class="description-title" id="to-dresden">To Dresden 🚴🇪🇺🇨🇿🇩🇪</h2>' in page
    )


def test_sync_collections_prefers_generated_astro(monkeypatch, tmp_path):
    paths = build_site_paths(tmp_path)
    source_dir = paths.source_dir
    page_dir = paths.page_dir
    generated_dir = paths.generated_dir
    static_dir = source_dir / "_static"
    static_dir.mkdir(parents=True)

    (source_dir / "collection-taiwan.md").write_text(
        "# Wrong Title\n",
        encoding="utf-8",
    )
    (source_dir / "collection-taiwan.astro").write_text(
        """---
import CollectionPage from '../../components/CollectionPage.astro';

const title = "Taiwan";
const base = import.meta.env.BASE_URL.endsWith('/')
  ? import.meta.env.BASE_URL
  : `${import.meta.env.BASE_URL}/`;
---

<CollectionPage title={title} headings={[]}>
  <h1>Taiwan</h1>
</CollectionPage>
""",
        encoding="utf-8",
    )

    sync_collections(paths)

    synced_page = (page_dir / "taiwan.astro").read_text(encoding="utf-8")
    manifest = (generated_dir / "collections.ts").read_text(encoding="utf-8")

    assert 'const title = "Taiwan";' in synced_page
    assert "Wrong Title" not in synced_page
    assert '"slug": "taiwan"' in manifest


def test_elevation_canvas_is_wider_than_2_to_1():
    canvas = build_maxplotlib_elevation_canvas(
        traces=[{"x": [0, 1], "y": [10, 20], "color": "black"}],
        height=200,
    )
    fig, _ = canvas.plot(backend="matplotlib")

    width, height = fig.get_size_inches()
    assert width > 2 * height


def test_elevation_extension_matches_backend():
    assert elevation_extension_for_backend("plotly") == "html"
    assert elevation_extension_for_backend("tikzfigure") == "png"
    assert elevation_extension_for_backend("matplotlib") == "png"


def test_main_parses_places_from_yaml(monkeypatch, tmp_path):
    yaml_path = tmp_path / "taiwan.yml"
    yaml_path.write_text(
        "\n".join(
            [
                'collection_name: "Taiwan"',
                f'output_dir: "{tmp_path.as_posix()}"',
                "places:",
                '  - name: "Taipei"',
                "    lat: 25.0330",
                "    lon: 121.5654",
                "activity_ids:",
                '  - "123"',
            ]
        ),
        encoding="utf-8",
    )

    plot_map_calls = []

    class FakeActivity:
        activity_id = 123

        def plot_elevation(self, filepath, **kwargs):
            return None

    class FakeCollection:
        def __init__(self, name, activities, **kwargs):
            force_update = kwargs.get("force_update", False)
            print(force_update)
            self.activities = [FakeActivity()]

        def generate_gpx_assets(self, output_dir, **kwargs):
            return None

        def plot_map(self, filepath, **kwargs):
            plot_map_calls.append(kwargs)

        def plot_elevation(self, filepath, **kwargs):
            return None

        def generate_astro(self, filepath, **kwargs):
            Path(filepath).write_text("---\n", encoding="utf-8")

        def generate_activity_astro_pages(self, output_dir, **kwargs):
            pass

    monkeypatch.setattr("strava_collections.main.StravaCollection", FakeCollection)
    monkeypatch.setattr("strava_collections.collection.mapbox_token", "test-token")
    monkeypatch.setattr("strava_collections.main.sync_site", lambda site_root: None)
    monkeypatch.setattr(
        "sys.argv",
        ["strava-collections", "-i", str(yaml_path)],
    )

    main()

    assert len(plot_map_calls) == 3
    for call in plot_map_calls:
        assert "places" in call
        assert call["places"] == [{"name": "Taipei", "lat": 25.0330, "lon": 121.5654}]


def test_plot_map_colors_places_green_when_track_is_within_20km(monkeypatch):
    class DataFrameActivity:
        def __init__(self, coords):
            self.no_map = False
            self._coords = coords

        def to_dataframe(self):
            return __import__("pandas").DataFrame(self._coords, columns=["lat", "lon"])

    collection = StravaCollection.__new__(StravaCollection)
    collection._activities = [
        DataFrameActivity([(52.52, 13.405), (52.6, 13.5)]),
    ]

    monkeypatch.setattr("strava_collections.collection.mapbox_token", "test-token")

    fig = collection.plot_map(
        places=[
            {"name": "Berlin", "lat": 52.52, "lon": 13.405},
            {"name": "Paris", "lat": 48.8566, "lon": 2.3522},
        ]
    )

    marker_trace = fig.data[-1]
    assert marker_trace.marker.size == PLACE_MARKER_SIZE
    assert list(marker_trace.marker.color) == ["green", "red"]
