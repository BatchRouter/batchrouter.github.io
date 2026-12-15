#!/usr/bin/env python3
"""Render Wiz social cards and README illustrations from the sibling DesignWiz marks.

Run with Python 3 and a Chrome or Chromium executable:
    python scripts/render-wiz-cards.py --browser PATH
Use --workspace for sibling repositories in a different directory.
Pass project names to render only those cards.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from html import escape
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory


CSS = """
* { box-sizing: border-box }
body { margin: 0; width: 1200px; color: var(--ink); background: var(--bg);
  font: 28px/1.35 Inter, sans-serif; overflow: hidden }
main { height: var(--height); padding: 48px 56px; position: relative; }
main.ruled { border-top: 7px solid var(--accent) }
header { display: flex; align-items: center; gap: 16px; font-size: 30px;
  font-weight: 740; line-height: 1.15; }
header img { width: 56px; height: 56px }
header small { margin-left: auto; font-size: 23px; font-weight: 450; color: var(--muted) }
h1, p { margin: 0 }
h1 { margin-top: 38px; font-size: 60px; line-height: .99; letter-spacing: -.052em;
  font-weight: 760; }
p { color: var(--muted); margin-top: 16px }
strong, .accent { color: var(--accent) }
small { font: inherit }
pre, code, .result { font-family: Consolas, Menlo, monospace }
.panel { border: 2px solid var(--edge); border-radius: 14px; background: var(--panel) }
pre.panel { padding: 23px 26px; font-size: 24px; line-height: 1.55; margin: 26px 0 0 }
.tiles { margin-top: 30px; display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px }
.tiles div { border: 2px solid var(--edge); background: var(--panel); border-radius: 8px;
  padding: 12px 18px; font-size: 25px; font-weight: 650 }
.tiles span { color: var(--accent); margin-right: 10px }
.hero.large h1 { font-size: 83px; margin-top: 39px }
.hero.large p, .subheading { font-size: 34px; letter-spacing: -.035em; margin-top: 18px }
.result { font-size: 35px; font-weight: 700; color: var(--accent);
  border-top: 1px solid var(--edge); padding-top: 20px; margin-top: 17px }
.hero > .result { position: absolute; bottom: 45px; left: 56px; right: 56px }
.flow { margin-top: 26px; padding: 24px 25px; }
.flow-grid { display: grid; grid-template-columns: 1fr 54px 1.12fr; align-items: center; }
.flow-grid > .panel { padding: 10px 15px; background: rgba(130,145,176,.055);
  border-radius: 9px; font-size: 24px; color: var(--muted); }
.flow-grid code { color: var(--ink); display: block; font-size: 31px; font-weight: 700; }
.arrow { text-align: center; color: var(--accent); font-size: 38px }
.command { display: block; font-size: 31px; font-weight: 700; margin-top: 18px; }
.two-col { display: grid; grid-template-columns: 44% 56%; align-items: center; margin-top: 36px }
.two-col h1 { margin: 0; font-size: 68px }
.query { display: flex; align-items: center; padding: 10px 22px; border: 2px solid var(--accent);
  border-radius: 12px; font-size: 36px; font-weight: 690; gap: 20px; line-height: 1.35 }
.query small { margin-left: auto; font-size: .68em; color: var(--accent) }
.query-icon { width: .56em; height: .56em; margin: 0 .11em .14em 0; position: relative;
  border: .095em solid var(--accent); border-radius: 50%; display: inline-block }
.query-icon::after { content: ''; position: absolute; width: .28em; height: .095em;
  background: var(--accent); transform: rotate(45deg); right: -.22em; bottom: -.11em }
.search-list { margin-top: 15px; padding: 6px 20px }
.search-row { display: grid; grid-template-columns: 30px 1fr 46px; gap: 12px; align-items: center;
  font-size: 25px; font-weight: 640; padding: 7px 0 }
.search-row + .search-row { border-top: 1px solid var(--edge) }
.search-row small { display: block; color: var(--muted); font-size: 19px; font-weight: 450 }
.search-row small:last-child { text-align: right }
.search-row .filename small { text-align: left }
.file-icon { display: block; width: 20px; height: 25px; border: 2px solid var(--accent);
  border-radius: 4px; position: relative }
.file-icon::before { content: ''; position: absolute; left: 4px; right: 4px; top: 7px;
  height: 4px; border-block: 1px solid var(--accent) }
.file-icon.folder { height: 18px; margin-top: 4px }
.file-icon.folder::before { left: -2px; right: 7px; top: -7px; height: 5px;
  border: 2px solid var(--accent); border-bottom: 0; border-radius: 4px 4px 0 0 }
.readme .query { margin-top: 21px }
.readme .search-row { grid-template-columns: 36px minmax(0,1.1fr) 1fr 60px;
  padding: 11px 0; font-size: 33px }
.readme .search-row .path { font-size: 25px; text-align: left }
.drive { padding: 14px 16px 16px }
.drive .caption { display: flex; justify-content: space-between; align-items: baseline;
  font-size: 26px; font-weight: 700; padding-bottom: 13px }
.drive small { font-size: 22px; color: var(--muted); font-weight: 450 }
.treemap { display: grid; gap: 3px; height: 286px; grid-template-columns: repeat(10, 1fr);
  grid-template-rows: repeat(10, 1fr) }
.treemap div { display: flex; flex-direction: column; justify-content: center;
  border: 1px solid #ffffff24; border-radius: 8px; padding: 6px 11px;
  font-size: 24px; font-weight: 730; line-height: 1.12; white-space: nowrap; }
.treemap div small { display: block; font-size: .82em; color: var(--ink); margin-top: 4px }
.treemap .media { background: #22654f; grid-area: 1 / 1 / 11 / 5; font-size: 35px; }
.treemap .media.selected { border: 3px solid var(--accent) }
.treemap .photos { background: #214e4e; grid-area: 1 / 5 / 5 / 11 }
.treemap .projects { background: #294d5c; grid-area: 5 / 5 / 11 / 8 }
.treemap .downloads { background: #304351; grid-area: 5 / 8 / 9 / 11; font-size: 22px; }
.treemap .documents { background: #3b4055; grid-area: 9 / 8 / 11 / 11; font-size: 18px; }
.treemap .collection { background: #214e4e; grid-area: 1 / 5 / 7 / 11 }
.treemap .clips { background: #294d5c; grid-area: 7 / 5 / 11 / 11 }
.drive-flow { display: grid; grid-template-columns: 1fr 65px 1fr; align-items: center; margin-top: 20px }
.drive-note { margin-top: 14px }
.start h1 { font-size: 78px; letter-spacing: -.025em; max-width: 760px }
.start header { color: var(--accent); font-size: 40px }
.start p { margin-top: 48px; font-size: 33px }
.start footer { position: absolute; bottom: 44px; color: var(--muted); font-size: 27px }
.platforms { position: absolute; top: 191px; right: 66px; width: 247px;
  display: grid; gap: 13px; font-size: 29px; font-weight: 650; color: var(--accent); }
.platforms div { background: var(--panel); border-radius: 12px; padding: 10px 18px }
.start.readme h1 { font-size: 54px; max-width: none; margin-top: 23px }
.start-steps { margin-top: 53px; display: grid; grid-template-columns: 1fr 32px 1.17fr 32px 1.33fr;
  align-items: center; }
.start-steps .panel { padding: 20px; min-height: 218px; font-size: 25px; color: var(--muted); }
.start-steps strong, .start-steps code { margin-top: 37px; display: block; color: var(--accent);
  font-size: 38px; line-height: 1.12; }
.docs { padding: 22px 44px }
.docs header { font-size: 23px; height: 46px; gap: 12px }
.docs header img { width: 39px; height: 39px }
.docs .line { height: 1px; background: var(--edge); position: absolute; inset: 78px 0 auto }
.docs .two-col { grid-template-columns: 53% 42%; gap: 5%; margin-top: 133px }
.docs p { font-size: 19px }
.docs .panel { overflow: hidden; box-shadow: 0 12px 40px #090e14; }
.docs .panel h2 { margin: 0; font: 13px Consolas, monospace; background: #1c2a35;
  padding: 13px 15px; color: var(--muted) }
.docs .panel div { padding: 22px 24px 23px }
.docs .panel p { font-size: 15px; margin-top: 13px }
.docs .panel code { font-size: 16px; color: #ffd393 }
.docs .panel u { color: var(--accent); font-weight: 700 }
.zip { padding: 84px 53px 53px }
.zip::before { content: ''; position: absolute; inset: 15px; border: 2px solid var(--edge);
  border-radius: 24px; pointer-events: none }
.zip::after { content: ''; position: absolute; top: 47px; left: 53px; width: 104px; height: 7px;
  border-radius: 4px; background: var(--accent) }
.zip header { font-size: 43px }
.zip h1 { font-size: 63px; line-height: 1.16; letter-spacing: -.028em }
.zip p { margin-top: 48px; font-size: 32px }
.zip p small { display: block; margin-top: 12px; font-size: 27px }
.zip .panel { position: absolute; top: 132px; right: 55px; width: 550px; padding: 10px; }
.zip .panel img { display: block; width: 100%; height: auto; }
"""

TERMINALS = {
    "BenchWiz": ("Time commands and I/O.", "Repeat runs and keep the raw measurements.", "#a0df93", [
        "benchwiz io --size-mib 16 --repeat 3",
        "3 samples per benchmark, 2 warmup rounds",
        "Sequential write + sync",
        "  824.78 MiB/s at the median",
    ]),
    "GrepWiz": ("Search inside files.", "Regex, context and replacement previews.", "#ffa475", [
        "grepwiz -F -C 1 'ERROR' logs",
        "logs/service.log-2-INFO request started",
        "logs/service.log:3:ERROR request timed out",
        "logs/service.log-4-INFO retry queued",
    ]),
    "HashWiz": ("Hash and verify your files.", "Portable manifests and exact duplicates.", "#ffd871", [
        "hashwiz check checksums.json --root backup",
        "ok  notes.txt",
        "ok  report.csv",
        "Checked 2 files using blake3.",
    ]),
    "WatchWiz": ("See files change live.", "Native events, filters and JSON Lines.", "#ff9397", [
        "watchwiz --kind create --max-events 1 .",
        "watchwiz: watching 1 path(s) (native)",
        r"1797283893528  create  C:\demo\notes.txt",
    ]),
}

TRANSFERS = {
    "CopyWiz": ("Copy your files.<br>Verify what arrived.", "File transfers and byte verification",
                "#ffbe5c", "#362512", ("Source", "Photos/"), ("Destination", "Photos-verified/"),
                "cwz copy --verify ./Photos ./Photos-verified", "✓ verified: 3 files, 0 mismatches"),
    "McpWiz": ("Wiz file tools,<br>inside your MCP client.", "Read-only tools in a local workspace",
               "#89b9ff", "#172b4c", ("Tool call", "searchwiz_search"), ("Query", "meeting-notes"),
               None, "→ notes/meeting-notes.txt"),
}

RESULTS = (
    ("Project brief.pdf", "Documents / Studio", "PDF"),
    ("Project Atlas", "Documents / Studio", "Folder"),
    ("project-roadmap.md", "Documents / Planning", "MD"),
    ("project-cover.png", "Pictures / Studio", "PNG"),
)

DEMO_BG = "radial-gradient(ellipse at 93% 4%, #183b31, transparent 70%), linear-gradient(130deg, #151d21, #101514)"
DEMO_COLORS = (DEMO_BG, "#edf8f4", "#b8d5cb", "#172325", "#294141", "#72dfbc")
START_COLORS = ("#171a14", "#f7f5eb", "#ceccba", "#272a1e", "#494632", "#ffda77")


def document(root, project, height, style, colors, body, subtitle="", slug=None):
    font = (root / "CoreWiz/presentation/fonts/wiz-inter.woff2").as_uri()
    mark = (root / "DesignWiz/marks" / f"{slug or project.lower()}.svg").as_uri()
    background, ink, muted, panel, edge, accent = colors
    details = f"<small>{escape(subtitle)}</small>" if subtitle else ""
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<style>@font-face {{ font-family: Inter; src: url("{font}"); font-weight: 100 900 }}
:root {{ --height: {height}px; --bg: {background}; --ink: {ink}; --muted: {muted};
         --panel: {panel}; --edge: {edge}; --accent: {accent} }}
{CSS}</style><main class="{style}">
<header><img src="{mark}" alt="">{escape(project)}{details}</header>
{body}</main></html>"""


def terminal_card(root, project):
    heading, subtitle, accent, lines = TERMINALS[project]
    colors = ("#131821", "#f5f7fb", "#c1cfde", "#10151e", "#344150", accent)
    command, *output = map(escape, lines)
    body = f'<h1>{heading}</h1><p>{subtitle}</p><pre class="panel"><strong>$</strong> {command}'
    body += "\n" + "\n".join(output) + "</pre>"
    return document(root, project, 630, "ruled", colors, body)


def transfer_card(root, project, readme=False):
    heading, subtitle, accent, gradient, source, target, command, result = TRANSFERS[project]
    colors = (f"radial-gradient(ellipse at 94% 24%, {gradient}, transparent 73%), #12141a",
              "#f8f8ff", "#d9dce6", "#15171e", "#30333d", accent)
    result = f'<div class="result">{escape(result)}</div>'
    if not readme:
        body = f'<h1>{heading}</h1><p>{subtitle}</p>{result}'
        return document(root, project, 630, "hero large", colors, body)
    left, right = (f'<div class="panel">{label}<code>{value}</code></div>'
                   for label, value in (source, target))
    sample = f'<code class="command">{escape(command)}</code>' if command else ""
    body = f"""<p class="subheading">{subtitle}</p><section class="panel flow">
      <div class="flow-grid">{left}<span class="arrow">→</span>{right}</div>
      {sample}{result}</section>"""
    return document(root, project, 560, "readme", colors, body)


def search_card(root, readme=False):
    rows = []
    for name, path, kind in RESULTS:
        icon = "file-icon folder" if kind == "Folder" else "file-icon"
        location = f'<small class="path">{path}</small>'
        filename = name if readme else name + location
        rows.append(f'<div class="search-row"><span class="{icon}"></span>'
                    f'<div class="filename">{filename}</div>{location if readme else ""}'
                    f'<small>{kind}</small></div>')
    panel = ('<section><div class="panel query"><span class="query-icon"></span>project'
             '<small>4 matches</small></div><div class="panel search-list">'
             + "".join(rows) + "</div></section>")
    if readme:
        return document(root, "SearchWiz", 590, "readme", DEMO_COLORS, panel, "Sample index")
    body = f"""<div class="two-col"><div><h1>Find files<br><strong>by name</strong></h1>
      <p>Windows, macOS, and Linux</p></div>{panel}</div>"""
    return document(root, "SearchWiz", 630, "", DEMO_COLORS, body, "Sample index")


def drive_panel(caption, capacity, folders):
    tiles = "".join(f'<div class="{css}">{name}<small>{size} GB</small></div>'
                    for css, name, size in folders)
    return (f'<section class="panel drive"><div class="caption">{caption}'
            f'<small>{capacity} GB</small></div><div class="treemap">{tiles}</div></section>')


def space_card(root, readme=False):
    first = drive_panel("Demo drive", 80, (
        ("media selected", "Media", 32), ("photos", "Photos", 20), ("projects", "Projects", 14),
        ("downloads", "Downloads", 10), ("documents", "Documents", 4),
    ))
    if readme:
        second = drive_panel("Media", 32, (
            ("media", "Film.mov", 14), ("collection", "Collection", 10), ("clips", "Clips", 8),
        ))
        body = (f'<div class="drive-flow">{first}<span class="arrow">→</span>{second}</div>'
                '<p class="drive-note">Open Media to find the 14 GB film.</p>')
        return document(root, "SpaceWiz", 590, "readme", DEMO_COLORS, body, "Sample drive")
    body = f"""<div class="two-col"><div><h1>Find what’s<br>filling <strong>your<br>drive</strong></h1>
      <p>Windows, macOS, and Linux</p></div>{first}</div>"""
    return document(root, "SpaceWiz", 630, "", DEMO_COLORS, body, "Sample drive")


def start_card(root, readme=False):
    if readme:
        body = """<h1>Find and verify a Linux installer</h1><section class="start-steps">
          <div class="panel">Operating system<strong>Linux</strong></div><div class="arrow">→</div>
          <div class="panel">CopyWiz download<strong>DEB for x64</strong></div><div class="arrow">→</div>
          <div class="panel">Verify the file<code>SHA256SUMS</code></div></section>"""
        return document(root, "StartWiz", 568, "start readme ruled", START_COLORS, body)
    body = """<h1>Download the<br>Wiz tools</h1><p>Installers, archives and SHA-256 manifests</p>
      <aside class="platforms"><div>Windows</div><div>macOS</div><div>Linux</div></aside>
      <footer>BatchRouter</footer>"""
    return document(root, "StartWiz", 630, "start ruled", START_COLORS, body)


def directory_card(root):
    labels = ("Find a file or search text", "Copy and verify a backup",
              "See what fills a drive", "Test an API or connect MCP")
    tiles = "".join(f"<div><span>↗</span>{label}</div>" for label in labels)
    body = f"""<h1>Free tools for files,<br>storage and APIs</h1>
      <p>Open source for Windows, macOS and Linux.</p><div class="tiles">{tiles}</div>"""
    return document(root, "Wiz tools", 630, "ruled", START_COLORS, body, slug="wiz-tools")


def doc_card(root):
    colors = ("#111a22", "#edf7ff", "#b1cfde", "#0f1820", "#273b4a", "#82ccf8")
    body = """<div class="line"></div><div class="two-col">
      <div><h1>Wiz tools<br>documentation</h1>
      <p>Install a tool, follow a working example or look up a command.<br>
      Includes Windows, macOS and Linux instructions.</p></div>
      <section class="panel"><h2><strong>● ● ●</strong> &nbsp; Verify a copy</h2>
      <div><code><strong>$</strong> cwz copy --verify ./Photos ./Backup</code>
      <p>BLAKE3 compares the source and copied file contents.</p>
      <p><u>Try it with CopyWiz ↗</u></p></div></section></div>"""
    return document(root, "DocWiz", 630, "docs", colors, body)


def zip_card(root):
    colors = ("#101c22", "#edf8f9", "#b3cdd1", "#182d34", "#345c66", "#57dbce")
    screenshot = (root / "ZipWiz/site/assets/zipwiz-desktop.png").as_uri()
    body = f"""<h1>Open, create<br>and check<br><strong>archives</strong></h1>
      <p>Desktop app and <strong><code>zwz</code></strong><small>Windows · macOS · Linux</small></p>
      <div class="panel"><img src="{screenshot}" alt="ZipWiz archive window"></div>"""
    return document(root, "ZipWiz", 630, "zip", colors, body)


def cards(root, selected):
    def wanted(project):
        return not selected or project in selected

    for project in TERMINALS:
        if wanted(project):
            yield f"{project}/docs/assets/social-card.png", 630, terminal_card(root, project)
    for project in TRANSFERS:
        if wanted(project):
            yield f"{project}/site/assets/social-card.png", 630, transfer_card(root, project)
            yield f"{project}/docs/media/readme.png", 560, transfer_card(root, project, readme=True)
    for project, builder, height, directory in (
        ("SearchWiz", search_card, 590, "site"),
        ("SpaceWiz", space_card, 590, "site"),
        ("StartWiz", start_card, 568, "src"),
    ):
        if wanted(project):
            yield f"{project}/{directory}/assets/social-card.png", 630, builder(root)
            yield f"{project}/docs/media/readme.png", height, builder(root, readme=True)
    for project, target, builder in (
        ("batchrouter.github.io", "assets/social-card.png", directory_card),
        ("DocWiz", "site/assets/social-card.png", doc_card),
        ("ZipWiz", "site/assets/social-card.png", zip_card),
    ):
        if wanted(project):
            yield f"{project}/{target}", 630, builder(root)


def render(browser, root, card, check):
    relative, height, html = card
    target = root / relative
    with TemporaryDirectory(prefix="wiz-card-") as directory:
        work = Path(directory)
        page = work / "card.html"
        png = work / "card.png"
        page.write_text(html, encoding="utf-8")
        subprocess.run(
            [str(browser), "--headless=new", "--no-first-run", "--disable-background-networking",
             "--disable-gpu", "--force-device-scale-factor=1", "--hide-scrollbars",
             "--allow-file-access-from-files", f"--user-data-dir={work / 'profile'}",
             f"--window-size=1200,{height}", "--virtual-time-budget=1500",
             f"--screenshot={png}", page.as_uri()],
            timeout=60, capture_output=True, check=True,
        )
        data = png.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">II", data[16:24]) != (1200, height):
        raise ValueError(f"{relative}: unexpected PNG encoding or dimensions")
    if target.read_bytes() == data:
        print(f"Current {relative}")
        return True
    if check:
        print(f"Drift {relative}")
        return False
    target.write_bytes(data)
    print(f"Updated {relative}")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", required=True, type=Path, help="Chrome or Chromium executable")
    parser.add_argument("--workspace", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--check", action="store_true", help="compare PNGs without writing")
    parser.add_argument("projects", nargs="*", help="project names, defaults to all supported cards")
    args = parser.parse_args()
    root = args.workspace.resolve()
    browser = args.browser.resolve(strict=True)
    selected = set(args.projects)
    known = set(TERMINALS) | set(TRANSFERS) | {
        "batchrouter.github.io", "DocWiz", "SearchWiz", "SpaceWiz", "StartWiz", "ZipWiz",
    }
    if selected - known:
        parser.error(f"unsupported projects: {', '.join(sorted(selected - known))}")
    with ThreadPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(lambda card: render(browser, root, card, args.check),
                                    cards(root, selected)))
    return int(not all(results))


if __name__ == "__main__":
    raise SystemExit(main())
