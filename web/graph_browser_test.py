"""Exercise the graph editor, worker and certificate round trip on three viewports."""

import json
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from evolution.run import analyze

URL = "http://127.0.0.1:4243/workbench"
fixture = json.loads(Path("evidence/graph/record-loss.json").read_text())
expected = analyze(fixture)
assert expected["status"] in ("PASS", "NO_STRATEGY"), expected

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        executable_path=shutil.which("chromium") or shutil.which("google-chrome")
    )
    for size in [(1440, 900), (768, 1024), (390, 844)]:
        page = browser.new_page(viewport=dict(zip(("width", "height"), size)))
        page.goto(URL)
        page.get_by_role("button", name="Open graph editor").click()
        page.get_by_text("Components and version paths").wait_for()
        page.get_by_label("Component ID").fill("logger")
        page.get_by_role("button", name="Add component").click()
        page.locator(".map").get_by_text("logger").wait_for()
        page.get_by_label("New version ID").fill("preview")
        page.get_by_role("button", name="Add version with existing contracts").click()
        page.get_by_label("Graph example").select_option("1")
        page.get_by_role("button", name="Run verification").click()
        page.locator(".toolbar").get_by_text(expected["status"], exact=True).wait_for()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator(".work nav").get_by_role("link", name="Evidence").click()
        with page.expect_download() as download:
            page.get_by_role("button", name="Export report").click()
        assert json.loads(download.value.path().read_text()) == expected
        with page.expect_download() as download:
            page.get_by_role("button", name="Export proof").click()
        page.locator('input[type="file"]').set_input_files(download.value.path())
        page.get_by_text("Uploaded proof · PASS", exact=False).wait_for()
        if expected.get("witness"):
            page.locator(".work nav").get_by_role(
                "link", name="Counterexamples"
            ).click()
            page.get_by_text("Independent replay · PASS").wait_for()
        page.locator(".work nav").get_by_role("link", name="Overview").click()
        for value, name in [("4", "graph/drained-key-change"), ("5", "qnx-qpp-pair")]:
            target = analyze(json.loads(Path(f"evidence/{name}.json").read_text()))
            page.get_by_label("Graph example").select_option(value)
            page.get_by_role("button", name="Run verification").click()
            page.locator(".toolbar").get_by_text(
                target["status"], exact=True
            ).wait_for()
            page.locator(".work nav").get_by_role("link", name="Evidence").click()
            with page.expect_download() as download:
                page.get_by_role("button", name="Export report").click()
            assert json.loads(download.value.path().read_text()) == target
            page.locator(".work nav").get_by_role("link", name="Overview").click()
        if size[0] == 1440:
            page.get_by_label("Graph example").select_option("6")
            page.locator(".work nav").get_by_role("link", name="Interactions").click()
            page.locator("summary").filter(has_text="Playback tool").click()
            assert (
                page.get_by_role(
                    "link",
                    name="lib/libplayback/public/playback/signal_event.h",
                    exact=False,
                ).count()
                == 2
            )
            page.locator(".work nav").get_by_role("link", name="Overview").click()
            page.get_by_label("Graph example").select_option("4")
            page.get_by_label("Model unblock and disconnect pulses").check()
            page.get_by_role("checkbox", name="1", exact=True).first.uncheck()
            page.get_by_role("button", name="Run verification").click()
            page.locator(".toolbar").get_by_text("NO_STRATEGY", exact=True).wait_for()
            page.locator(".work nav").get_by_role(
                "link", name="Counterexamples"
            ).click()
            page.get_by_text("Independent replay · PASS").wait_for()
            page.get_by_text("stale unblock", exact=False).first.wait_for()
            page.locator(".work nav").get_by_role("link", name="Transitions").click()
            page.get_by_text("Initial state blocked", exact=False).wait_for()
            page.locator(".work nav").get_by_role("link", name="Overview").click()
            components = [f"component{i}" for i in range(7)]
            large = {
                "schema": "concord/graph-1",
                "links": [],
                "horizon": 6,
                "components": {name: ["one", "two"] for name in components},
                "initial": {name: "one" for name in components},
                "goal": {name: "two" for name in components},
                "moves": {name: [["one", "two"]] for name in components},
            }
            page.locator('input[type="file"]').set_input_files(
                {
                    "name": "bounded.json",
                    "mimeType": "application/json",
                    "buffer": json.dumps(large).encode(),
                }
            )
            page.locator(".toolbar").get_by_text("NO_STRATEGY", exact=True).wait_for()
            page.locator(".work nav").get_by_role("link", name="Transitions").click()
            page.get_by_text("127 proof states", exact=False).wait_for()
            assert (
                page.locator("summary").filter(has_text="Moves remaining").count()
                == 100
            )
            page.locator(".work nav").get_by_role("link", name="Overview").click()
        page.locator('input[type="file"]').set_input_files(
            {
                "name": "duplicate.json",
                "mimeType": "application/json",
                "buffer": b'{"schema":"x","schema":"y"}',
            }
        )
        page.locator(".toolbar").get_by_text("UNKNOWN", exact=True).wait_for()
        assert "Duplicate" in page.locator("pre.danger").inner_text()
        page.close()
        print(f"{size[0]}px graph edit, run, parity and proof round trip passed")
