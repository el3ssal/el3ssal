import pathlib, re, sys, urllib.error, urllib.request

urls = set()
for name in ("README.md", "SECURITY.md"):
    text = pathlib.Path(name).read_text(errors="ignore")
    for url in re.findall(r"https?://[^\s()\[\]<>]+", text):
        urls.add(url.rstrip(").,;:>*" + chr(34)))

failed = []
for url in sorted(urls):
    if "security/advisories/new" in url:
        print("SKIP", url)
        continue
    request = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0 link-check"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            print(response.status, url)
    except urllib.error.HTTPError as error:
        if error.code in (403, 405, 429):
            print("WARN", error.code, url)
        else:
            print("FAIL", error.code, url)
            failed.append(url)
    except Exception as error:
        print("WARN", error, url)

print(f"Checked {len(urls)} links; {len(failed)} failed.")
sys.exit(1 if failed else 0)
