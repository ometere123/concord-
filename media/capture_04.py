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
    say(
        "Concord verifies whether QNX-targeted components can change in a compatible order.",
        6,
    )

    def load(path, verdict):
        t.goto("http://127.0.0.1:4243/workbench")
        t.locator("input[type=file]").first.set_input_files(path)
        t.locator(".toolbar").get_by_text(verdict, exact=True).wait_for()

    load("evidence/qnx-playback-pair.json", "PASS")
    tab("Interactions")
    t.locator(".paper details summary").first.click()
    say(
        "Pinned QPP playback revisions increase the payload limit from 1,016 to 4,088 octets.",
        8,
    )
    tab("Counterexamples")
    say("Upgrading the tool first violates the old connector's frame limit.", 7)
    tab("Transitions")
    t.locator(".paper details summary").first.click()
    say(
        "The solver finds a connector-first sequence under declared drain and byte-order assumptions.",
        8,
    )
    tab("Evidence")
    with t.expect_download() as dl:
        click("Export proof")
    t.locator("input[type=file]").set_input_files(dl.value.path())
    t.get_by_text("Uploaded proof · PASS", exact=False).wait_for()
    say(
        "The browser independently checks the exported proof using the shared Python kernel.",
        8,
    )
    proof = json.loads(dl.value.path().read_text())
    proof["digest"] = "0" * 64
    t.locator("input[type=file]").set_input_files(
        dict(
            name="forged.json",
            mimeType="application/json",
            buffer=json.dumps(proof).encode(),
        )
    )
    t.get_by_text("Uploaded proof · FAIL", exact=False).wait_for()
    say("A modified model digest is rejected.", 6)
    load("evidence/graph/incompatible-order.json", "NO_STRATEGY")
    tab("Counterexamples")
    say(
        "In a separate interrupted-interaction model, a blind retry can apply a second effect.",
        8,
    )
    tab("Transitions")
    say(
        "The semantic range and recovery contracts demand conflicting orders. The bounded loss is checked.",
        8,
    )
    load("evidence/ipc-stale-unblock.json", "NO_STRATEGY")
    tab("Counterexamples")
    say(
        "The QNX lifecycle model replays a stale unblock against a reused receive identifier.",
        8,
    )
    t.goto("http://127.0.0.1:4243/codelab")
    say(
        "Reproduce the cases in the codelab. QNX lifecycle results are bounded host models.",
        6,
    )
    captions.append((time.monotonic() - start, ""))
    ctx.close()
    source = t.video.path()
    b.close()


def stamp(s):
    return f"00:{int(s//60):02}:{int(s%60):02},{int(s%1*1000):03}"


srt = Path("artifacts/concord-0.4.srt")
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
        """pad=1440:900:0:0:color=0x18212C,subtitles=artifacts/concord-0.4.srt:force_style='Fontname=DejaVu Sans,Fontsize=8,Outline=0,MarginV=10'""",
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
        "artifacts/concord-0.4.mp4",
    ],
    check=True,
)
