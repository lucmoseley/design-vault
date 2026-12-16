import json
import os
import sys
import traceback

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(__file__)
SCRIPTS = os.path.join(HERE, "..", "plugin", "skills", "design-round", "scripts")
sys.path[:0] = [SCRIPTS, HERE]
import page_clock  # noqa: E402
import siblings  # noqa: E402


def answer(browser, access, job):
    logged = []
    ctx = browser.new_context()
    try:
        page_clock.PageClock().install(ctx)  # #760
        ctx.on("console", lambda m: logged.append(m.text))
        if job["init"]:
            ctx.add_init_script(job["init"])
        faults, unmeasured = access.pause_answer(
            ctx, job["url"], job["carousels"], [], watch_ms=job["watch_ms"]
        )
    except PlaywrightError:
        return {"error": traceback.format_exc()}
    finally:
        ctx.close()
    return {"faults": faults, "unmeasured": unmeasured, "logged": logged}


if __name__ == "__main__":
    jobs = json.loads(sys.argv[1])
    access = siblings.load(SCRIPTS, "check-access.py")
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            done = {name: answer(browser, access, job) for name, job in jobs.items()}
        finally:
            browser.close()
    json.dump(done, sys.stdout)
