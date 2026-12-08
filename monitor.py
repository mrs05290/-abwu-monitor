import json
import os
import time
import urllib.request
import urllib.error
from datetime import datetime, timezone, timedelta

KST = timezone(timedelta(hours=9))
TARGETS = [
    ("ABWU Homepage", "https://abwubeautyacademy.vercel.app/"),
    ("ABWU robots.txt", "https://abwubeautyacademy.vercel.app/robots.txt"),
    ("ABWU sitemap.xml", "https://abwubeautyacademy.vercel.app/sitemap.xml"),
    ("buy-going Tistory", "https://buy-going.tistory.com/"),
    ("abwu Tistory", "https://abwu.tistory.com/"),
    ("JaeJune GameNote PC", "https://jaejune-game.blogspot.com/"),
    ("JaeJune GameNote Mobile (?m=1)", "https://jaejune-game.blogspot.com/?m=1"),
    ("JaeJune GameNote Sitemap", "https://jaejune-game.blogspot.com/sitemap.xml"),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8",
}

results = []
failures = []

for name, url in TARGETS:
    time.sleep(1.0)
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            code = resp.getcode()
            final_url = resp.geturl()
            results.append((name, url, code, final_url, "OK"))
            if code >= 400:
                failures.append(f"- **{name}** ({url}): HTTP {code}")
    except urllib.error.HTTPError as e:
        if e.code == 429:
            results.append((name, url, 429, url, "Rate-limited on shared runner IP (skipped)"))
        else:
            results.append((name, url, e.code, url, f"HTTPError: {e.reason}"))
            failures.append(f"- **{name}** ({url}): HTTP {e.code} ({e.reason})")
    except Exception as e:
        results.append((name, url, 0, url, str(e)))
        failures.append(f"- **{name}** ({url}): {e}")

now_kst = datetime.now(KST).strftime("%Y-%m-%d %H:%M KST")
lines = [f"## ABWU & Blog Daily Monitor ({now_kst})", "", "| Target | Status | Final URL |", "| --- | --- | --- |"]
for name, url, code, final_url, msg in results:
    lines.append(f"| {name} | {code} ({msg}) | {final_url} |")

report = "\n".join(lines) + "\n"
print(report)

summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
if summary_path:
    with open(summary_path, "a", encoding="utf-8") as f:
        f.write(report)

with open("last-status.json", "w", encoding="utf-8") as f:
    json.dump({"checked_at": now_kst, "failures": failures, "count": len(results)}, f, ensure_ascii=False, indent=2)

if failures:
    print("FAILURES DETECTED:\n" + "\n".join(failures))
    raise SystemExit(1)
