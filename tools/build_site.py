#!/usr/bin/env python3
"""Build the bilingual site into _site/.

Usage:
    python3 tools/build_site.py           # build, print warnings
    python3 tools/build_site.py --strict  # also fail if any "TODO" remains (use before going live)

Requires Python 3.11+ and nothing else.
English pages go to the site root, Japanese pages to /ja/.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import re
import shutil
import sys
import tomllib
from pathlib import Path

from banner import svg as banner_svg

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
STATIC = ROOT / "static"
OUT = ROOT / "_site"
LANGS = ["en", "ja"]
PAGES = ["index", "research", "publications", "cv"]
TOKEN = re.compile(r"\{\{([a-zA-Z_]+)(?::([^}|]+)(?:\|([^}]*))?)?\}\}")

errors: list[str] = []
THEME = "sunset"
warnings: list[str] = []


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def lang_prefix(lang: str) -> str:
    return "" if lang == "en" else f"{lang}/"


def page_file(page: str) -> str:
    return f"{page}.html"


def link_file(page: str) -> str:
    """Link target for a page: home links go to the folder ("./"), matching the
    canonical URL, so search engines don't treat /index.html as a duplicate of /."""
    return "./" if page == "index" else page_file(page)


def public_url(domain: str, lang: str, page: str) -> str:
    path = lang_prefix(lang) + ("" if page == "index" else page_file(page))
    return f"https://{domain}/{path}"


def render_links(site: dict, t: dict) -> str:
    items = []
    if site.get("email") and "TODO" not in site["email"]:
        items.append((t["email_label"], f"mailto:{site['email']}"))
    for key, label in [("google_scholar", "Google Scholar"), ("orcid", "ORCID"),
                       ("researchgate", "ResearchGate"), ("github", "GitHub"), ("linkedin", "LinkedIn")]:
        if site.get(key):
            items.append((label, site[key]))
    if not items:
        return ""
    lis = "".join(f'<li><a href="{esc(u)}" rel="me">{esc(l)}</a></li>' for l, u in items)
    return f'<ul class="links">{lis}</ul>'


def render_photo(root: str, name: str) -> str:
    for ext in ("jpg", "jpeg", "png", "webp"):
        if (STATIC / "img" / f"headshot.{ext}").exists():
            return f'<img class="photo" src="{root}static/img/headshot.{ext}" alt="{esc(name)}">'
    initials = "".join(p[0] for p in "Wataru Takeda".split())
    return f'<div class="photo photo-initials" aria-hidden="true">{initials}</div>'


def render_figure(root: str, filename: str, caption: str) -> str:
    if not (STATIC / "img" / filename).exists():
        return ""  # figures are optional; add the image file to show it
    cap = f"<figcaption>{esc(caption)}</figcaption>" if caption else ""
    return (f'<figure><img src="{root}static/img/{esc(filename)}" alt="{esc(caption)}" '
            f'loading="lazy">{cap}</figure>')


def render_publications(pubs: dict, root: str, t: dict) -> str:
    entries = pubs.get("pub", [])
    if not entries:
        return f'<p class="note">{esc(t["no_publications"])}</p>'
    selfs = pubs.get("self_names", [])
    by_year: dict[int, list[dict]] = {}
    for p in entries:
        for field in ("authors", "title", "venue", "year"):
            if field not in p:
                errors.append(f"publications.toml: entry missing '{field}': {p.get('title', p)}")
        by_year.setdefault(int(p.get("year", 0)), []).append(p)
    out = []
    for year in sorted(by_year, reverse=True):
        out.append(f'<h2 class="pub-year">{year}</h2><ol class="pubs">')
        for p in by_year[year]:
            authors = esc(p.get("authors", ""))
            for n in selfs:
                authors = authors.replace(esc(n), f"<strong>{esc(n)}</strong>")
            links = []
            if p.get("doi"):
                links.append(f'<a href="https://doi.org/{esc(p["doi"])}">DOI</a>')
            elif p.get("url"):
                links.append(f'<a href="{esc(p["url"])}">Article</a>')
            if p.get("pdf"):
                links.append(f'<a href="{root}static/{esc(p["pdf"])}">PDF</a>')
            note = f'<span class="pub-note">{esc(p["note"])}</span>' if p.get("note") else ""
            out.append(
                "<li>"
                f'<span class="pub-title">{esc(p.get("title", ""))}</span>'
                f'<span class="pub-authors">{authors}</span>'
                f'<span class="pub-venue">{esc(p.get("venue", ""))}</span>{note}'
                + (f'<div class="pub-links">{"".join(links)}</div>' if links else "")
                + "</li>"
            )
        out.append("</ol>")
    return "\n".join(out)


def render_banner(page: str, values: dict) -> str:
    if page != "index":
        return f'<div class="banner banner-slim">{banner_svg(slim=True, theme=THEME)}{banner_svg(slim=True, mobile=True, theme=THEME)}</div>'
    hero = (
        '<div class="wrap"><section class="hero">'
        f'{values["photo"]}'
        '<div class="hero-text">'
        f'<h1>{values["name"]}</h1>'
        f'<p class="role">{values["role"]}<br>{values["affiliation"]}</p>'
        f'<p class="tagline">{values["tagline"]}</p>'
        f'{values["links"]}'
        '</div></section></div>'
    )
    return f'<div class="banner banner-tall">{banner_svg(theme=THEME)}{banner_svg(mobile=True, theme=THEME)}</div>{hero}'


def render_nav(lang: str, current: str, t: dict) -> str:
    parts = []
    for page in PAGES:
        cls = ' class="active" aria-current="page"' if page == current else ""
        parts.append(f'<a href="{link_file(page)}"{cls}>{esc(t["nav_" + page])}</a>')
    return "\n      ".join(parts)


def fill(text: str, values: dict, root: str, where: str) -> str:
    def repl(m: re.Match) -> str:
        key, arg, extra = m.group(1), m.group(2), m.group(3)
        if key == "figure":
            return render_figure(root, arg or "", extra or "")
        if key in values:
            return values[key]
        errors.append(f"{where}: unknown token {{{{{key}}}}}")
        return m.group(0)
    return TOKEN.sub(repl, text)


def person_jsonld(site: dict, cfg: dict, domain: str) -> str:
    """schema.org Person data so search engines link the site to the same person's profiles."""
    same_as = [site[k] for k in ("google_scholar", "orcid", "researchgate", "linkedin", "github") if site.get(k)]
    data = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": cfg["en"]["name"],
        "alternateName": cfg["ja"].get("name") or None,
        "url": f"https://{domain}/",
        "image": f"https://{domain}/static/img/headshot.jpg",
        "jobTitle": "Postdoctoral Research Associate",
        "worksFor": {"@type": "CollegeOrUniversity", "name": "University of Arizona"},
        "alumniOf": [{"@type": "CollegeOrUniversity", "name": "University of Arizona"},
                     {"@type": "CollegeOrUniversity", "name": "Coe College"}],
        "email": f"mailto:{site['email']}" if site.get("email") else None,
        "sameAs": same_as,
    }
    data = {k: v for k, v in data.items() if v}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"


def build() -> None:
    cfg = tomllib.loads((CONTENT / "site.toml").read_text(encoding="utf-8"))
    pubs = tomllib.loads((CONTENT / "publications.toml").read_text(encoding="utf-8"))
    site = cfg["site"]
    global THEME
    THEME = site.get("theme", "sunset")
    domain = site["domain"]
    base_tpl = (ROOT / "templates" / "base.html").read_text(encoding="utf-8")
    year = str(dt.date.today().year)
    has_cv = (STATIC / "files" / "cv.pdf").exists()

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(STATIC, OUT / "static")

    sitemap = []
    for lang in LANGS:
        t = dict(cfg["en"])           # English as fallback for missing keys
        t.update({k: v for k, v in cfg[lang].items() if v != ""})
        if lang != "en" and not cfg[lang].get("name"):
            warnings.append(f"site.toml [{lang}] name is empty; using English name")
        root = "" if lang == "en" else "../"
        other = "ja" if lang == "en" else "en"
        for page in PAGES:
            src = CONTENT / lang / f"{page}.html"
            body = src.read_text(encoding="utf-8")
            switch_href = (root + lang_prefix(other) + link_file(page)) if lang == "en" \
                else (root + link_file(page))
            switch_href = switch_href.replace("/./", "/").replace("../.", "..") if switch_href.endswith("./") else switch_href
            email_html = (f'<a href="mailto:{esc(site["email"])}">{esc(site["email"])}</a>'
                          if site.get("email") else "")
            scholar_note = ""
            if site.get("google_scholar"):
                label = "Google Scholar"
                scholar_note = f'<p class="lead">→ <a href="{esc(site["google_scholar"])}">{label}</a></p>'
            values = {
                **{k: esc(str(v)) for k, v in t.items()},
                "lang": lang,
                "root": root,
                "base": "",
                "photo": render_photo(root, t["name"]),
                "links": render_links(site, t),
                "publications": render_publications(pubs, root, t),
                "scholar_note": scholar_note,
                "email": email_html,
                "cv_download": (f'<p><a class="button" href="{root}static/files/cv.pdf">'
                                f'{esc(t["download_cv"])}</a></p>') if has_cv else "",
            }
            content = fill(body, values, root, str(src.relative_to(ROOT)))
            page_title = t["name"] if page == "index" else f'{t["title_" + page]} | {t["name"]}'
            values.update({
                "content": content,
                "page_title": esc(page_title),
                "nav": render_nav(lang, page, t),
                "banner": render_banner(page, values),
                "canonical": public_url(domain, lang, page),
                "jsonld": person_jsonld(site, cfg, domain) if page == "index" else "",
                "url_en": public_url(domain, "en", page),
                "url_ja": public_url(domain, "ja", page),
                "switch_href": switch_href,
                "switch_lang": other,
                "switch_label": esc(cfg[other]["lang_name"]),
                "year": year,
                "theme": THEME,
            })
            out_html = fill(base_tpl, values, root, "templates/base.html")
            dest = OUT / lang_prefix(lang) / page_file(page)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(out_html, encoding="utf-8")
            sitemap.append(public_url(domain, lang, page))

    # 404 page (GitHub Pages serves /404.html for missing paths, so use absolute URLs)
    t = cfg["en"]
    nf = base_tpl
    nf_values = {k: esc(str(v)) for k, v in t.items()}
    nf_values.update({
        "lang": "en", "root": "/", "base": "/",
        "content": (f'<h1>{esc(t["not_found_title"])}</h1><p>{esc(t["not_found_text"])}</p>'
                    f'<p><a href="/">{esc(t["back_home"])}</a> · '
                    f'<a href="/ja/">{esc(cfg["ja"]["back_home"])}</a></p>'),
        "page_title": esc(t["not_found_title"]), "nav": "", "banner": "",
        "canonical": f"https://{domain}/404.html", "jsonld": "", "url_en": f"https://{domain}/",
        "url_ja": f"https://{domain}/ja/", "switch_href": "/ja/",
        "switch_lang": "ja", "switch_label": esc(cfg["ja"]["lang_name"]), "year": year, "theme": THEME,
    })
    (OUT / "404.html").write_text(fill(nf, nf_values, "/", "404"), encoding="utf-8")

    today = dt.date.today().isoformat()
    urls = "".join(f"<url><loc>{u}</loc><lastmod>{today}</lastmod></url>" for u in sitemap)
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n',
        encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: https://{domain}/sitemap.xml\n")
    (OUT / "CNAME").write_text(domain + "\n")
    (OUT / ".nojekyll").write_text("")


def check(strict: bool) -> None:
    link = re.compile(r'(?:href|src)="([^"]+)"')
    for f in OUT.rglob("*.html"):
        rel = f.relative_to(OUT)
        text = f.read_text(encoding="utf-8")
        if rel.name != "404.html":
            for target in link.findall(text):
                if re.match(r"^(https?:|mailto:|#)", target):
                    continue
                path = (f.parent / target.split("#")[0]).resolve()
                if not path.exists():
                    errors.append(f"{rel}: broken link -> {target}")
        visible = re.sub(r"<[^>]+>", " ", text)
        n = visible.count("TODO")
        if n:
            (errors if strict else warnings).append(f"{rel}: {n} TODO placeholder(s) left")


def main() -> int:
    strict = "--strict" in sys.argv
    build()
    check(strict)
    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("error:", e)
    pages = len(list(OUT.rglob("*.html")))
    print(f"Built {pages} pages into {OUT.relative_to(ROOT)}/"
          + (" with errors" if errors else ""))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
