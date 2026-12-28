"""Synchroniseer de openbare bronrepo en verzamel een statisch Pages-artefact."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import re
import subprocess
import tempfile

root = Path.cwd()
runner_temp = Path(os.environ["RUNNER_TEMP"])
site = runner_temp / "professional-site"
reserved = ["/.git/", "/.github/", "/CNAME", "/README.md",
            "/SYNC_STATUS.json", "/404.html", "/.nojekyll"]

def run(*cmd, **kwargs):
    return subprocess.run(cmd, check=True, text=True, **kwargs)

def validate(source):
    for name in ("index.html", "reader.js", "style.css", "paginas.json",
                 "vendor/marked.min.js", "vendor/purify.min.js", "404.markdown"):
        if not (source / name).is_file():
            raise ValueError(f"Ontbrekend sitebestand: {name}")
    catalog = json.loads((source / "paginas.json").read_text(encoding="utf-8"))
    pages = catalog["pages"]
    if not pages or catalog.get("repo") != "website":
        raise ValueError("Ongeldige paginaconfiguratie; bewerken moet verwijzen naar Website.")
    seen = set()
    for page in pages:
        page_id = page["id"]
        if not re.fullmatch(r"[a-z0-9-]+", page_id) or page_id in seen:
            raise ValueError(f"Ongeldig of dubbel pagina-id: {page_id}")
        seen.add(page_id)
        if not (source / "content" / (page_id + ".md")).is_file():
            raise ValueError(f"Ontbrekende pagina: {page_id}")
        for icon in [page.get("icon")] + [t.get("icon") for t in page.get("topics", [])]:
            if icon and not (source / icon).is_file():
                raise ValueError(f"Ontbrekende afbeelding: {icon}")

def mirror(source, destination, excludes):
    destination.mkdir(parents=True, exist_ok=True)
    run("rsync", "-a", "--delete",
        *[f"--exclude={x}" for x in excludes], str(source) + "/", str(destination) + "/")

def legacy_404():
    raw = (root / "404.markdown").read_text(encoding="utf-8")
    if raw.startswith("---"):
        raw = raw.split("---", 2)[2].lstrip()
    raw = raw.replace('const root="/";',
        'const root=location.pathname==="/professional"||location.pathname.startsWith("/professional/")?"/professional/":"/";')
    raw = raw.replace('<a href="/">Naar de startpagina</a>',
        '<a id="home-link" href="/professional/">Naar de startpagina</a><script>document.getElementById("home-link").href=root;</script>')
    (root / "404.html").write_text(raw, encoding="utf-8")

with tempfile.TemporaryDirectory(prefix="website-", dir=runner_temp) as temp:
    source = Path(temp) / "website"
    run("git", "clone", "--depth", "1", "--single-branch", "--branch", "main",
        "https://github.com/allardstrijker/website.git", str(source))
    validate(source)
    revision = run("git", "-C", str(source), "rev-parse", "HEAD", capture_output=True).stdout.strip()
    mirror(source, root, reserved)
    # Het domein van Website mag nooit op Professional worden ingesteld.
    (root / "CNAME").unlink(missing_ok=True)
    (root / ".nojekyll").touch()
    legacy_404()
    status = {"source": "allardstrijker/website", "branch": "main",
              "commit": revision, "last_checked_month": datetime.now(timezone.utc).strftime("%Y-%m")}
    (root / "SYNC_STATUS.json").write_text(json.dumps(status, indent=2) + "\n", encoding="utf-8")
    mirror(root, site, ["/.git/", "/.github/", "/CNAME", "/README.md",
                        "/SYNC_STATUS.json", "/_config.yml", "/404.markdown"])
    print(f"Broncommit: {revision}; {len(json.loads((root / 'paginas.json').read_text())['pages'])} pagina's.")
