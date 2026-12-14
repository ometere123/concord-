"""Record the running production build on the loopback preview."""

import json, shutil, time, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

folder = Path("/tmp/concord-movie")
folder.mkdir(exist_ok=True)
captions = []
with sync_playwright() as p:
    b = p.chromium.launch(
        executable_path=shutil.which("chromium") or shutil.which("google-chrome")
    )
    size = dict(width=1440, height=810)
    ctx = b.new_context(viewport=size, record_video_dir=folder, record_video_size=size)
    t = ctx.new_page()
    start = time.monotonic()
    t.set_default_timeout(20000)

    def say(msg, seconds=6):
        print(msg, flush=True)
        captions.append((time.monotonic() - start, msg))
        t.wait_for_timeout(seconds * 1000)

    def click(text):
        item = t.get_by_text(text, exact=True).first
        item.hover()
        t.wait_for_timeout(350)
        item.click()

    def tab(text):
        t.locator(".work nav").get_by_text(text, exact=True).click()
        t.evaluate("scrollTo(0,150)")

    def run(verdict="PASS"):
        click("Run verification →")
        t.locator(".toolbar").get_by_text(verdict, exact=True).wait_for()

    t.goto("http://127.0.0.1:4243/")
    say("Can a release fail between two compatible endpoints?", 6)
    click("Workbench →")
    say("Concord runs a bounded QNX host model in your browser.", 5)
    click("QPP control")
    run()
    t.locator("summary").click()
    t.locator("pre").first.evaluate(
        "e=>window.scrollTo(0,e.getBoundingClientRect().bottom+scrollY-690)"
    )
    say("The CLI extracted Vehicle/Speed from the QPP v1.1.0 catalog.", 6)
    say("Both snapshots are identical. The retry protocol is synthetic.", 6)
    click("Retry sample")
    run()
    tab("Interactions")
    say("Four client and server pairs agree on wire format and units.", 6)
    say("Only the old client with the new server fails on blind retry.", 6)
    tab("Counterexamples")
    say("Request 42 arrives as attempt 100.", 4)
    click("Next event →")
    say("The server commits one persistent effect.", 4)
    click("Next event →")
    say("The reply is interrupted. The client cannot see the commit.", 6)
    click("Next event →")
    say("Attempt 101 bypasses the new deduplication key. Two effects.", 6)
    tab("Transitions")
    say("The checked policy changes the client first.", 5)
    t.evaluate("scrollBy(0,280)")
    say("The new client keeps the attempt ID. Retry covers both worlds.", 6)
    tab("Overview")
    click("Client first")
    run("NO_STRATEGY")
    say("Require server first. Neither retry nor skip works in both worlds.", 6)
    click("Observe commit")
    run()
    tab("Transitions")
    t.evaluate("scrollBy(0,210)")
    say("With a reliable observation, skip after commit and retry otherwise.", 7)
    tab("Evidence")
    with t.expect_download() as dl:
        click("Export policy ↓")
    proof = json.loads(dl.value.path().read_text())
    say("The independent checker reconstructs each observation partition.", 6)
    del proof["root"]["observations"]["committed"]
    t.locator("input[type=file]").set_input_files(
        dict(
            name="missing.json",
            mimeType="application/json",
            buffer=json.dumps(proof).encode(),
        )
    )
    t.get_by_text("Uploaded policy · FAIL", exact=False).wait_for()
    say("Remove one outcome. The uploaded proof fails its check.", 6)
    tab("Overview")
    click("Pending handover")
    run("NO_STRATEGY")
    tab("Counterexamples")
    say("A second model carries a pending request across replacement.", 6)
    say("The next server cannot reuse the previous key scheme.", 5)
    t.locator("header nav").get_by_text("Evidence").click()
    say("The frozen oracle tests a finite family of synthetic assumptions.", 6)
    say("No native execution or real upstream defect is claimed.", 5)
    click("Codelab")
    say("Follow the codelab and check your own release assumptions.", 6)
    captions.append((time.monotonic() - start, ""))
    ctx.close()
    source = t.video.path()
    b.close()


def stamp(s):
    return f"00:{int(s//60):02}:{int(s%60):02},{int(s%1*1000):03}"


srt = Path("media/demo.srt")
srt.write_text(
    "".join(
        f"{i+1}\n{stamp(a)} --> {stamp(b)}\n{msg}\n\n"
        for i, ((a, msg), (b, _)) in enumerate(zip(captions, captions[1:]))
    )
)
subprocess.run(
    [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-i",
        str(source),
        "-vf",
        """pad=1440:900:0:0:color=0x18212C,subtitles=media/demo.srt:force_style='Fontname=DejaVu Sans,Fontsize=8,Outline=0,MarginV=10'""",
        "-c:v",
        "libx264",
        "-threads",
        "4",
        "-preset",
        "veryfast",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        "artifacts/demo-0.1.mp4",
    ],
    check=True,
)
