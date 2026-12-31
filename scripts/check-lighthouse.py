"""Run mobile Lighthouse against the built production site, with Chrome on PATH."""

import json
import os
import shutil
import subprocess
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread


PAGES = ("/", "/about/", "/posts/", "/2017-emscripten/", "/when-www-stopped-working/")
CATEGORIES = ("performance", "accessibility", "best-practices", "seo")
REPORTS = Path("dist/lighthouse")


def audit(lighthouse, url, report):
    # Local resources use HTTP. Block remote HTTPS embeds and disable telemetry.
    subprocess.run([
        lighthouse, url, "--quiet", "--no-enable-error-reporting", "--chrome-flags=--headless",
        "--blocked-url-patterns=https://*", "--only-categories=" + ",".join(CATEGORIES),
        "--output=json", "--output=html", f"--output-path={report}",
    ], check=True)
    result = json.loads(report.with_suffix(".report.json").read_text(encoding="utf-8"))
    if result.get("runtimeError") or result["finalDisplayedUrl"] != url:
        raise RuntimeError(f"Lighthouse could not audit {url}")
    return result


def failed_audits(result, category):
    for ref in result["categories"][category]["auditRefs"]:
        item = result["audits"][ref["id"]]
        if item["score"] == 0 or item["scoreDisplayMode"] == "error":
            yield ref["id"]


@contextmanager
def serve_build():
    handler = partial(SimpleHTTPRequestHandler, directory="dist/www")
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()


def main():
    lighthouse = shutil.which("lighthouse")
    if not lighthouse:
        raise SystemExit("Run the Lighthouse command in README.md.")
    REPORTS.mkdir(parents=True, exist_ok=True)
    summary = [
        "### Mobile Lighthouse on the local build",
        "",
        "| Page | Performance | Accessibility | Best practices | SEO | Failed audits |",
        "| ---- | ----------- | ------------- | -------------- | --- | ------------------- |",
    ]
    regressions = []
    with serve_build() as base:
        for path in PAGES:
            result = audit(lighthouse, base + path, REPORTS / (path.strip("/") or "home"))
            scores = [str(round(result["categories"][key]["score"] * 100)) for key in CATEGORIES]
            failures = {key: set(failed_audits(result, key)) for key in CATEGORIES[1:]}
            ids = [f"`{item}`" for items in failures.values() for item in sorted(items)]
            summary.append("| " + " | ".join([path, *scores, ", ".join(ids) or "None"]) + " |")
            regressions.extend(f"{path} {key}" for key in sorted(failures["accessibility"]))

    summary.extend(["", "Local scores exclude production caching, compression and external HTTPS embeds."])
    output = "\n".join(summary) + "\n"
    print(output)
    if "GITHUB_STEP_SUMMARY" in os.environ:
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as file:
            file.write(output)
    if regressions:
        raise SystemExit("Accessibility failures on " + ", ".join(regressions))


if __name__ == "__main__":
    main()
