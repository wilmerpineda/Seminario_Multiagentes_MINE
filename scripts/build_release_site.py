"""Construye únicamente los recursos liberados del seminario."""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import shutil
import subprocess
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="Fecha simulada YYYY-MM-DD")
    parser.add_argument("--include-drafts", action="store_true")
    parser.add_argument("--clean", action="store_true")
    parser.add_argument("--render-quarto", action="store_true")
    return parser.parse_args()


def visible(week: dict, today: dt.date, include_drafts: bool) -> bool:
    if include_drafts:
        return week.get("status") != "hidden"
    release_date = week.get("release_date")
    return (
        week.get("status") == "released"
        and bool(release_date)
        and dt.date.fromisoformat(release_date) <= today
    )


def entries(value: str | dict | list[str | dict] | None) -> list[dict]:
    if value is None:
        return []
    raw = value if isinstance(value, list) else [value]
    normalized: list[dict] = []
    for item in raw:
        normalized.append(item if isinstance(item, dict) else {"label": Path(item).stem, "path": item})
    return normalized


def published_path(source: str) -> str:
    path = Path(source)
    if path.suffix in {".qmd", ".ipynb"}:
        path = path.with_suffix(".html")
    return str(path).replace("\\", "/")


def render_or_copy(source_value: str, render_quarto: bool) -> None:
    source = ROOT / source_value
    if source.suffix == ".qmd":
        if render_quarto:
            subprocess.run(["quarto", "render", source_value], cwd=ROOT, check=True)
        return
    if source.suffix == ".ipynb":
        target = SITE / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        return
    target = SITE / source.relative_to(ROOT)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)


def notebook_sources(source_value: str) -> list[str]:
    source = ROOT / source_value
    sources = [source_value]
    if source.suffix == ".qmd":
        sources.extend(
            str(path.relative_to(ROOT)).replace("\\", "/")
            for path in sorted(source.parent.glob("*.ipynb"))
        )
    return sources


def render_entries(items: Iterable[dict], render_quarto: bool) -> None:
    for item in items:
        render_or_copy(item["path"], render_quarto)


def link(label: str, path: str) -> str:
    return f'<a href="{html.escape(published_path(path))}">{html.escape(label)}</a>'


def main() -> None:
    options = parse_args()
    today = dt.date.fromisoformat(options.date) if options.date else dt.date.today()
    config = json.loads((ROOT / "release.json").read_text(encoding="utf-8"))
    weeks = [week for week in config["weeks"] if visible(week, today, options.include_drafts)]

    if options.clean and SITE.exists():
        resolved = SITE.resolve()
        if resolved.parent != ROOT.resolve() or resolved.name != "_site":
            raise RuntimeError(f"Destino de limpieza inesperado: {resolved}")
        shutil.rmtree(resolved)
    SITE.mkdir(exist_ok=True)

    for relative in (Path("assets/styles/course.css"), Path("assets/brand/logo-externado.png")):
        target = SITE / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative, target)

    rows: list[str] = []
    for week in weeks:
        slide_items = entries(week.get("slides"))
        lab_items = entries(week.get("lab"))
        extra_items = entries(week.get("extras"))
        render_entries(slide_items, options.render_quarto)
        render_entries(lab_items, options.render_quarto)
        render_entries(extra_items, options.render_quarto)

        notebook_items = entries(week.get("notebook"))
        for item in notebook_items:
            for source in notebook_sources(item["path"]):
                render_or_copy(source, options.render_quarto)

        slide_links = "<br>".join(link(item["label"], item["path"]) for item in slide_items)
        practice = [link("Notebooks", item["path"]) for item in notebook_items]
        practice.extend(link(item["label"], item["path"]) for item in lab_items + extra_items)
        rows.append(
            f"<tr><td>{week['week']}</td><td><strong>{html.escape(week['title'])}</strong></td>"
            f"<td>{slide_links}</td><td>{'<br>'.join(practice)}</td></tr>"
        )

    document = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Modelos Multiagentes</title><link rel="stylesheet" href="assets/styles/course.css">
<style>main{{width:min(1120px,calc(100% - 32px));margin:40px auto}}header{{border-bottom:3px solid var(--gold);margin-bottom:28px}}table{{width:100%;border-collapse:collapse;background:var(--surface)}}th,td{{padding:12px;border-bottom:1px solid var(--line);vertical-align:top;text-align:left}}.notice{{border-left:5px solid var(--gold);padding:12px 16px;background:var(--surface);margin:20px 0}}</style>
</head><body><main><header><p style="color:var(--violet);font-weight:800">UNIVERSIDAD EXTERNADO DE COLOMBIA</p>
<h1>Modelos Multiagentes</h1><p>Agentes inteligentes, conocimiento empresarial y coordinación.</p></header>
<div class="notice">Material disponible al {today.isoformat()}. Las semanas futuras se liberan desde el repositorio docente.</div>
<table><thead><tr><th>Semana</th><th>Tema</th><th>Presentaciones</th><th>Práctica y apoyo</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
</main></body></html>"""
    homepage = ROOT / "site" / "index.html"
    if homepage.exists():
        for filename in ("index.html", "site.css", "site.js"):
            shutil.copy2(ROOT / "site" / filename, SITE / filename)
        pdf_source = ROOT / "output" / "pdf"
        if pdf_source.exists():
            pdf_target = SITE / "materiales"
            pdf_target.mkdir(parents=True, exist_ok=True)
            for pdf in pdf_source.glob("*.pdf"):
                shutil.copy2(pdf, pdf_target / pdf.name)
    else:
        (SITE / "index.html").write_text(document, encoding="utf-8")
    print(f"Sitio construido: {len(weeks)} semana(s) visible(s)")


if __name__ == "__main__":
    main()
