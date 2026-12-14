"""Run against the production test harness on port 4243."""

import json, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from .run import analyze

base = "http://127.0.0.1:4243"
with sync_playwright() as p:
    b = p.chromium.launch(
        executable_path=shutil.which("chromium") or shutil.which("google-chrome")
    )
    t = b.new_page()
    t.set_default_timeout(15000)
    errors = []
    t.on("pageerror", lambda e: errors.append(str(e)))
    for width in [390, 768, 1440]:
        t.set_viewport_size(dict(width=width, height=900))
        for path in [
            "/",
            "/codelab",
            "/docs",
            "/evidence",
            "/workbench",
            "/workbench/interactions",
            "/workbench/transitions",
            "/workbench/evidence",
            "/workbench/counterexamples",
        ]:
            t.goto(base + path)
            t.locator("h1").wait_for()
            t.evaluate("document.fonts.ready")
            assert t.evaluate("document.documentElement.scrollWidth<=innerWidth"), (
                width,
                path,
            )
            if path == "/":
                t.screenshot(path=f"/tmp/home{width}.png")
    print("27 route/width checks passed")
    m = json.loads(Path("evolution/sample.json").read_text())
    models = [
        m,
        json.loads(Path("evolution/pending.json").read_text()),
        dict(m, horizon=4),
        dict(m, allowC=False),
        dict(m, allowC=False, observe=True),
        dict(m, reverse=True),
        dict(m, operation="other"),
        json.loads(Path("evidence/qpp.json").read_text())["model"],
    ]
    actual = t.evaluate(
        """models=>new Promise(resolve=>{const all=[],w=new Worker('/worker.js',{type:'module'});w.onmessage=e=>{all.push(e.data);if(all.length===models.length)resolve(all);else w.postMessage({model:models[all.length]})};w.postMessage({model:models[0]});setTimeout(()=>resolve([]),12000)})""",
        models,
    )
    assert actual == list(map(analyze, models)), str(actual)[:180]
    print("8 identical reports")
    t.goto(base + "/workbench")

    def click(label):
        t.get_by_text(label, exact=True).first.click()

    def run(verdict="PASS"):
        click("Run verification →")
        t.get_by_text(verdict, exact=True).first.wait_for()

    click("Run verification →")
    click("Cancel")
    t.get_by_text("Cancelled").wait_for()
    t.locator("input[type=file]").set_input_files("evolution/sample.json")
    t.locator(".toolbar").get_by_text("PASS", exact=True).wait_for()
    for name in [
        "Overview",
        "Interactions",
        "Counterexamples",
        "Transitions",
        "Evidence",
    ]:
        t.locator(".work nav").get_by_text(name, exact=True).click()
        if name == "Counterexamples":
            for _ in range(3):
                click("Next event →")
        t.screenshot(path="/tmp/" + name + ".png", full_page=True)
    with t.expect_download() as dl:
        click("Export policy ↓")
    assert json.loads(dl.value.path().read_text()) == actual[0]["certificate"]
    t.locator("input[type=file]").set_input_files(dl.value.path())
    t.get_by_text("Uploaded proof · PASS", exact=False).wait_for()
    click("Overview")
    click("Client first")
    run("NO_STRATEGY")
    t.locator(".work nav").get_by_text("Evidence", exact=True).click()
    with t.expect_download() as loss:
        click("Export loss proof ↓")
    t.locator("input[type=file]").set_input_files(loss.value.path())
    t.get_by_text("Uploaded proof · PASS", exact=False).wait_for()
    click("Overview")
    click("Observe commit")
    run()
    assert not errors, errors
    print("cancel, import, export, check, restricted order and observation passed")
