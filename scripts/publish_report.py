#!/usr/bin/env python3
"""Przygotuj statyczne wydanie i archiwum; publikację Git wykonuje osobny krok.

Python 3.10+, wyłącznie biblioteka standardowa. Skrypt nie używa sieci.
"""

from __future__ import annotations

import argparse
from datetime import date
import hashlib
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import tempfile


MONTHS = (
    "", "stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca",
    "lipca", "sierpnia", "września", "października", "listopada", "grudnia",
)
WEEKDAYS = ("poniedziałek", "wtorek", "środa", "czwartek", "piątek", "sobota", "niedziela")
MARKERS = ("HEAD", "NAV")


class Document(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.opens = {tag: 0 for tag in ("html", "head", "body")}
        self.closes = self.opens.copy()
        self.in_title = False
        self.title_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in self.opens:
            self.opens[tag] += 1
        if tag == "title":
            self.in_title = True

    def handle_endtag(self, tag: str) -> None:
        if tag in self.closes:
            self.closes[tag] += 1
        if tag == "title":
            self.in_title = False

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)


def parse_date(value: str) -> date:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError("Data musi mieć format YYYY-MM-DD.")
    result = date.fromisoformat(value)
    if result.weekday() >= 5:
        raise ValueError("Raportów nie publikuje się w soboty ani niedziele.")
    return result


def date_label(value: str) -> str:
    day = date.fromisoformat(value)
    return f"{day.day} {MONTHS[day.month]} {day.year}"


def strip_managed(content: str) -> str:
    """Usuń wyłącznie bloki tego skryptu, bez zmiany pozostałych znaków."""
    for marker in MARKERS:
        start = f"<!-- REPORT-SITE-{marker}:START -->"
        end = f"<!-- REPORT-SITE-{marker}:END -->"
        if content.count(start) != content.count(end) or content.count(start) > 1:
            raise ValueError(f"Uszkodzone lub zduplikowane znaczniki REPORT-SITE-{marker}.")
        content = re.sub(re.escape(start) + r".*?" + re.escape(end), "", content, flags=re.S)
    return content


def inspect_document(content: str) -> str:
    parser = Document()
    parser.feed(content)
    parser.close()
    if any(parser.opens[tag] != 1 or parser.closes[tag] != 1 for tag in parser.opens):
        raise ValueError("Plik musi zawierać jeden kompletny dokument html/head/body.")
    title = " ".join("".join(parser.title_parts).split())
    if not title:
        raise ValueError("Dokument nie ma niepustego elementu title.")
    return title


def digest(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


NAV_CSS = """
#report-site-navigation{box-sizing:border-box;max-width:950px;margin:0 auto;padding:12px 16px 0;font:400 14px/1.45 system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;color:var(--fg,var(--ink,var(--text,#17283b)))}
#report-site-navigation .report-site-nav-inner{display:flex;align-items:center;justify-content:space-between;gap:8px 16px;flex-wrap:wrap;border-bottom:1px solid var(--line,var(--border,#dce4ee));padding-bottom:12px}
#report-site-navigation .report-site-edition{font:inherit;color:var(--muted,#526579)}
#report-site-navigation .report-site-links{display:flex;gap:6px;flex-wrap:wrap}
#report-site-navigation .report-site-link{box-sizing:border-box;display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:8px 12px;border:1px solid var(--line,var(--border,#dce4ee));border-radius:10px;background:var(--card,var(--paper,#fff));color:var(--accent,#145b90);font:600 14px/1.35 system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;text-decoration:none;white-space:normal;overflow-wrap:normal}
#report-site-navigation .report-site-link:hover{text-decoration:underline}
#report-site-navigation .report-site-link:focus-visible{outline:3px solid currentColor;outline-offset:3px}
@media(max-width:420px){#report-site-navigation .report-site-nav-inner{align-items:flex-start}#report-site-navigation .report-site-links{width:100%}#report-site-navigation .report-site-link{flex:1;padding:8px}}
@media print{#report-site-navigation{display:none!important}}
""".strip()


def decorate(content: str, report_date: str, archived: bool) -> str:
    content = strip_managed(content)
    inspect_document(content)
    latest_href = "../" if archived else "./"
    archive_href = "./" if archived else "./archiwum/"
    download_href = f"./{report_date}.html" if archived else f"./archiwum/{report_date}.html"
    head = (
        "<!-- REPORT-SITE-HEAD:START -->\n"
        f'<meta name="report-date" content="{report_date}">\n'
        f'<style id="report-site-style">{NAV_CSS}</style>\n'
        "<!-- REPORT-SITE-HEAD:END -->"
    )
    nav = (
        "<!-- REPORT-SITE-NAV:START -->\n"
        '<div id="report-site-navigation" role="navigation" aria-label="Wydania raportu">'
        '<div class="report-site-nav-inner">'
        f'<span class="report-site-edition">Wydanie · <time datetime="{report_date}">{date_label(report_date)}</time></span>'
        '<div class="report-site-links">'
        f'<a class="report-site-link" href="{latest_href}">Najnowszy</a>'
        f'<a class="report-site-link" href="{archive_href}">Archiwum</a>'
        f'<a class="report-site-link" href="{download_href}" download="raport-{report_date}.html">Pobierz HTML</a>'
        '</div></div></div>\n'
        "<!-- REPORT-SITE-NAV:END -->"
    )
    # Oryginalne meta charset pozostaje na początku pliku (także przy odczycie offline).
    content = re.sub(r"(</head\s*>)", lambda match: head + match.group(1), content, count=1, flags=re.I)
    content = re.sub(r"(<body\b[^>]*>)", lambda match: match.group(1) + nav, content, count=1, flags=re.I)
    return content


ARCHIVE_CSS = """
:root{color-scheme:light;--bg:#f3f6fa;--card:#fff;--fg:#17283b;--muted:#526579;--line:#dce4ee;--accent:#145b90;--soft:#eaf3fa;font-size:18px}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){color-scheme:dark;--bg:#121b27;--card:#1d2a39;--fg:#f0f4f9;--muted:#b5c6d8;--line:#36475b;--accent:#a3d3ff;--soft:#263d53}}
:root[data-theme=dark]{color-scheme:dark;--bg:#121b27;--card:#1d2a39;--fg:#f0f4f9;--muted:#b5c6d8;--line:#36475b;--accent:#a3d3ff;--soft:#263d53}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:1rem/1.6 system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}a{color:var(--accent)}button,a{-webkit-tap-highlight-color:transparent}a:focus-visible,button:focus-visible{outline:3px solid var(--accent);outline-offset:4px}.report-site-wrap{max-width:760px;margin:0 auto;padding:0 20px}.report-site-header{padding:36px 0 24px}.report-site-kicker{margin:0;color:var(--accent);font-size:.75rem;font-weight:750;letter-spacing:.12em;text-transform:uppercase}h1{font-size:2.1rem;line-height:1.15;letter-spacing:-.035em;margin:12px 0}h2{font-size:1.18rem;line-height:1.4;margin:0}.report-site-lead{margin:0;color:var(--muted);max-width:38rem}.report-site-toolbar{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:24px}.report-site-button{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:9px 14px;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--fg);font:600 .85rem/1.35 system-ui,-apple-system,sans-serif;text-decoration:none;cursor:pointer}.report-site-button-primary{background:var(--accent);color:var(--bg);border-color:var(--accent)}.report-site-tools{display:none;gap:6px;flex-wrap:wrap}.report-site-js .report-site-tools{display:flex}.report-site-list-heading{font-size:.78rem;letter-spacing:.07em;text-transform:uppercase;color:var(--muted);margin:0 0 12px}.report-site-card{margin:0 0 12px}.report-site-card-link{display:block;border:1px solid var(--line);border-radius:16px;padding:20px;background:var(--card);color:var(--fg);text-decoration:none;transition:border-color .12s,box-shadow .12s}.report-site-card-link:hover{border-color:var(--accent);box-shadow:0 4px 20px #1020320a}.report-site-card-top{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:8px}.report-site-weekday{color:var(--muted);font-size:.78rem;text-transform:capitalize}.report-site-badge{padding:3px 8px;border-radius:999px;background:var(--soft);color:var(--accent);font-size:.68rem;font-weight:750}.report-site-open{margin-top:14px;font-size:.82rem;font-weight:650;color:var(--accent)}.report-site-note{margin:10px 0 0;color:var(--muted);font-size:.86rem}.report-site-footer{padding:20px 0 32px;color:var(--muted);font-size:.78rem;border-top:1px solid var(--line);margin-top:24px}.report-site-footer p{margin:0}.report-site-skip{position:absolute;left:12px;top:-100px;padding:12px;background:var(--card);z-index:20}.report-site-skip:focus{top:12px}@media(max-width:380px){.report-site-wrap{padding:0 14px}h1{font-size:1.85rem}.report-site-card-link{padding:17px}}@media(prefers-reduced-motion:reduce){*{transition:none!important}}@media print{.report-site-toolbar,.report-site-skip{display:none}body{background:#fff;color:#111}.report-site-card-link{break-inside:avoid;box-shadow:none}}
""".strip()


ARCHIVE_JS = """
(() => {
  const root = document.documentElement;
  const read = key => { try { return localStorage.getItem(key); } catch (_) { return null; } };
  const write = (key, value) => { try { localStorage.setItem(key, value); } catch (_) {} };
  const savedTheme = read('report-site-theme');
  if (savedTheme === 'light' || savedTheme === 'dark') root.dataset.theme = savedTheme;
  let size = Number(read('report-site-font-size')) || 18;
  size = Math.min(26, Math.max(16, size));
  const applySize = () => { root.style.fontSize = size + 'px'; write('report-site-font-size', String(size)); };
  applySize();
  document.getElementById('report-site-smaller').addEventListener('click', () => { size = Math.max(16, size - 1); applySize(); });
  document.getElementById('report-site-larger').addEventListener('click', () => { size = Math.min(26, size + 1); applySize(); });
  const themeButton = document.getElementById('report-site-theme');
  const isDark = () => root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  const updateThemeLabel = () => { themeButton.textContent = isDark() ? 'Jasny motyw' : 'Ciemny motyw'; };
  themeButton.addEventListener('click', () => { root.dataset.theme = isDark() ? 'light' : 'dark'; write('report-site-theme', root.dataset.theme); updateThemeLabel(); });
  updateThemeLabel();
  root.classList.add('report-site-js');
})();
""".strip()


def render_archive(reports: list[dict[str, str]]) -> str:
    cards = []
    for index, report in enumerate(reports):
        report_date = report["date"]
        day = date.fromisoformat(report_date)
        badge = '<span class="report-site-badge">Najnowsze wydanie</span>' if index == 0 else ""
        note = f'<p class="report-site-note">{escape(report["note"])}</p>' if report.get("note") else ""
        cards.append(
            '<article class="report-site-card">'
            f'<a class="report-site-card-link" href="./{report_date}.html" aria-label="{escape(report["title"], quote=True)}">'
            f'<div class="report-site-card-top"><span class="report-site-weekday">{WEEKDAYS[day.weekday()]}</span>{badge}</div>'
            f'<h2><time datetime="{report_date}">{date_label(report_date)}</time></h2>'
            f'{note}<div class="report-site-open">Otwórz raport <span aria-hidden="true">→</span></div>'
            '</a></article>'
        )
    return (
        '<!doctype html><html lang="pl"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<meta name="color-scheme" content="light dark">'
        '<meta name="description" content="Archiwum porannych przeglądów wiadomości, danych makroekonomicznych i rynków.">'
        '<title>Archiwum — Poranny przegląd</title>'
        f'<style>{ARCHIVE_CSS}</style></head><body>'
        '<a class="report-site-skip" href="#wydania">Przejdź do wydań</a>'
        '<div class="report-site-wrap"><header class="report-site-header">'
        '<p class="report-site-kicker">Poranny przegląd</p><h1>Archiwum wydań</h1>'
        '<p class="report-site-lead">Wiadomości z Polski i ze świata, makro i obserwowane instrumenty — dzień po dniu.</p>'
        '<div class="report-site-toolbar"><a class="report-site-button report-site-button-primary" href="../">Najnowszy raport</a>'
        '<div class="report-site-tools" role="group" aria-label="Ustawienia czytania">'
        '<button class="report-site-button" id="report-site-smaller" type="button" aria-label="Zmniejsz czcionkę">A−</button>'
        '<button class="report-site-button" id="report-site-larger" type="button" aria-label="Zwiększ czcionkę">A+</button>'
        '<button class="report-site-button" id="report-site-theme" type="button">Ciemny motyw</button>'
        '</div></div></header><main id="wydania">'
        f'<p class="report-site-list-heading">Liczba wydań: {len(reports)} · od najnowszego</p>'
        + "\n".join(cards)
        + '</main><footer class="report-site-footer"><p>Nowe raporty od poniedziałku do piątku. Źródła znajdują się w każdym wydaniu.</p></footer></div>'
        f'<script>{ARCHIVE_JS}</script></body></html>\n'
    )


def load_manifest(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    data = json.loads(path.read_bytes().decode("utf-8"))
    if not isinstance(data, dict) or data.get("schema_version") != 1 or not isinstance(data.get("reports"), list):
        raise ValueError("Nieobsługiwany format reports.json; oczekiwano schema_version=1.")
    reports = data["reports"]
    dates: set[str] = set()
    for report in reports:
        if not isinstance(report, dict):
            raise ValueError("Każdy wpis reports musi być obiektem.")
        value = report.get("date", "")
        if not isinstance(value, str):
            raise ValueError("Nieprawidłowa data w reports.json.")
        parse_date(value)
        if value in dates:
            raise ValueError(f"Zduplikowana data w reports.json: {value}.")
        dates.add(value)
        if report.get("path") != f"archiwum/{value}.html":
            raise ValueError(f"Nieprawidłowa ścieżka wydania {value}.")
        if not isinstance(report.get("title"), str) or not report["title"].strip():
            raise ValueError(f"Brak tytułu wydania {value}.")
        if not re.fullmatch(r"[0-9a-f]{64}", str(report.get("source_sha256", ""))):
            raise ValueError(f"Nieprawidłowy source_sha256 wydania {value}.")
        if "note" in report and not isinstance(report["note"], str):
            raise ValueError(f"Nieprawidłowa uwaga wydania {value}.")
    if reports and data.get("latest") != max(dates):
        raise ValueError("Pole latest nie zgadza się z najnowszą datą w reports.json.")
    return reports


def write_atomic(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="wb", dir=path.parent, delete=False, prefix=".report-write-") as temporary:
        temporary_path = Path(temporary.name)
        temporary.write(content.encode("utf-8"))
    try:
        temporary_path.replace(path)
    finally:
        temporary_path.unlink(missing_ok=True)


def publish(report_date: str, source_path: Path, site_root: Path, note: str | None) -> dict:
    parse_date(report_date)
    source = strip_managed(source_path.read_bytes().decode("utf-8"))
    title = inspect_document(source)
    manifest_path = site_root / "reports.json"
    previous = load_manifest(manifest_path)
    previous_same_day = next((entry for entry in previous if entry["date"] == report_date), None)
    # Pozostałe wydania pozostają w repozytorium; do dodania nowego nie trzeba
    # pobierać całej historii. Przy imporcie starszego pliku odczytamy latest.
    report = {
        "date": report_date,
        "title": title,
        "path": f"archiwum/{report_date}.html",
        "source_sha256": digest(source),
    }
    if note is not None:
        if note.strip():
            report["note"] = note.strip()
    elif previous_same_day and previous_same_day.get("note"):
        report["note"] = previous_same_day["note"]
    reports = [entry for entry in previous if entry["date"] != report_date] + [report]
    reports.sort(key=lambda entry: entry["date"], reverse=True)
    latest = reports[0]
    latest_source = source if latest["date"] == report_date else strip_managed((site_root / latest["path"]).read_bytes().decode("utf-8"))
    inspect_document(latest_source)
    if digest(latest_source) != latest["source_sha256"]:
        raise ValueError("Treść najnowszego wydania nie zgadza się z reports.json; przerwano przed zapisem.")
    manifest = {"schema_version": 1, "latest": latest["date"], "reports": reports}
    outputs = {
        site_root / report["path"]: decorate(source, report_date, archived=True),
        site_root / "index.html": decorate(latest_source, latest["date"], archived=False),
        site_root / "archiwum/index.html": render_archive(reports),
        manifest_path: json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
    }
    for path, content in outputs.items():
        write_atomic(path, content)
    return {"date": report_date, "latest": latest["date"], "report_count": len(reports), "files": [str(path) for path in outputs]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", required=True, help="Data wydania YYYY-MM-DD (poniedziałek–piątek).")
    parser.add_argument("--input", required=True, type=Path, help="Pełny, samodzielny raport HTML w UTF-8.")
    parser.add_argument("--site-root", required=True, type=Path, help="Katalog repozytorium strony.")
    parser.add_argument("--note", help="Opcjonalna krótka uwaga na karcie archiwum; pusty tekst usuwa wcześniejszą.")
    args = parser.parse_args()
    try:
        result = publish(args.date, args.input.resolve(), args.site_root.resolve(), args.note)
    except (OSError, UnicodeError, ValueError, TypeError) as error:
        print(f"Błąd: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
