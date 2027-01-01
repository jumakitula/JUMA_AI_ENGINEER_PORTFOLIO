#!/usr/bin/env python3
"""Generate publication pages, publications index, BibTeX/RIS files,
sitemap.xml, and robots.txt for JUMA_AI_ENGINEER_PORTFOLIO.

Zero external dependencies (Python 3 stdlib).
"""

from __future__ import annotations

import html
import json
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
PUBS_DIR = ROOT / "publications"
CITATIONS_DIR = ROOT / "citations"


def esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def header_html(site: dict[str, Any], active: str) -> str:
    items = [
        ("Research", "/research/", "research"),
        ("Publications", "/publications/", "publications"),
        ("Agents", "/#work", "agents"),
        ("More work", "/#more", "more"),
        ("Community", "/#community", "community"),
        ("CV", "/cv/", "cv"),
        ("Contact", "/#contact", "contact"),
    ]
    links = []
    for label, href, key in items:
        cur = ' aria-current="page"' if key == active else ""
        links.append(f'<a href="{href}"{cur}>{esc(label)}</a>')
    return f"""  <a class="skip-link" href="#main-content">Skip to main content</a>
  <div class="wrap">
    <header class="top">
      <a class="brand" href="/">{esc(site["short_brand"])}</a>
      <nav aria-label="Primary navigation">{" ".join(links)}</nav>
    </header>
  </div>"""


def footer_html(site: dict[str, Any]) -> str:
    p = site.get("profiles", {})
    return f"""  <div class="wrap">
    <footer>
      <div class="foot-inner">
        <span>{esc(site["name"])} &middot; {esc(site["location"])} &middot; <a href="mailto:{esc(site["email"])}">{esc(site["email"])}</a></span>
        <div class="foot-links">
          <a href="/research/">Research</a>
          <a href="/publications/">Publications</a>
          <a href="/cv/">CV</a>
          <a href="{esc(p["linkedin"])}" rel="me noopener">LinkedIn</a>
          <a href="{esc(p["github"])}" rel="me noopener">GitHub</a>
        </div>
      </div>
    </footer>
  </div>
  <script src="/assets/js/academic.js" defer></script>"""


def generate_bibtex(pub: dict[str, Any]) -> str:
    authors = " and ".join(a["citation_name"] for a in pub["authors"])
    return "\n".join([
        f'@misc{{{pub["id"]},',
        f'  author    = {{{authors}}},',
        f'  title     = {{{pub["title"]}}},',
        f'  year      = {{{pub["year"]}}},',
        f'  month     = {{jan}},',
        f'  publisher = {{{pub["publisher"]}}},',
        f'  version   = {{{pub["version"]}}},',
        f'  doi       = {{{pub["doi"]}}},',
        f'  url       = {{{pub["doi_url"]}}},',
        f'  note      = {{{pub.get("bibtex_note", pub["publication_type"])}}}',
        "}",
    ]) + "\n"


def generate_ris(pub: dict[str, Any], site: dict[str, Any]) -> str:
    base = site["base_url"].rstrip("/")
    page_url = f'{base}/publications/{pub["slug"]}/'
    pdf_url = f'{base}{pub["pdf_path"]}'
    lines = ["TY  - RPRT", f'TI  - {pub["title"]}']
    for a in pub["authors"]:
        lines.append(f'AU  - {a["citation_name"]}')
    lines.extend([
        f'PY  - {pub["year"]}',
        f'DA  - {pub["publication_date_scholar"]}',
        f'PB  - {pub["publisher"]}',
        f'DO  - {pub["doi"]}',
        f'UR  - {pub["doi_url"]}',
        f'L1  - {pdf_url}',
        f'L2  - {page_url}',
        f'LA  - {pub["language"]}',
        f'M3  - {pub["publication_type"]}',
        f'ET  - {pub["version"]}',
        f'AB  - {pub["abstract"]}',
    ])
    for kw in pub.get("keywords", []):
        lines.append(f"KW  - {kw}")
    if pub.get("license_url"):
        lines.append(f'N1  - License: {pub["license_name"]} ({pub["license_url"]})')
    lines.append(f'N1  - Peer-review status: {pub["peer_review_status"]}.')
    lines.append("ER  - ")
    return "\n".join(lines) + "\n"


def pub_jsonld(pub: dict[str, Any], site: dict[str, Any]) -> str:
    base = site["base_url"].rstrip("/")
    page_url = f'{base}/publications/{pub["slug"]}/'
    pdf_url = f'{base}{pub["pdf_path"]}'
    article: dict[str, Any] = {
        "@type": pub.get("resource_type_schema", "ScholarlyArticle"),
        "@id": f"{page_url}#publication",
        "headline": pub["title"],
        "name": pub["title"],
        "author": [
            {
                "@type": "Person",
                "name": a["full_name"],
                "givenName": a["given_name"],
                "familyName": a["family_name"],
                "affiliation": {"@type": "CollegeOrUniversity", "name": a["institution"]},
                "url": f"{base}/",
            }
            for a in pub["authors"]
        ],
        "datePublished": pub["publication_date"],
        "dateModified": pub["publication_date"],
        "inLanguage": pub["language"],
        "abstract": pub["abstract"],
        "description": pub["abstract"],
        "keywords": pub.get("keywords", []),
        "genre": pub["publication_type"],
        "version": pub["version"],
        "creativeWorkStatus": f'{pub["publication_status"]} ({pub["peer_review_status"]})',
        "isAccessibleForFree": True,
        "url": page_url,
        "mainEntityOfPage": page_url,
        "sameAs": [pub["doi_url"], pub["repository_url"]],
        "publisher": {"@type": "Organization", "name": pub["publisher"], "url": "https://zenodo.org"},
        "identifier": {"@type": "PropertyValue", "propertyID": "DOI", "value": pub["doi"]},
        "encoding": {
            "@type": "MediaObject",
            "contentUrl": pdf_url,
            "encodingFormat": "application/pdf",
            "name": pub["pdf_filename"],
            "contentSize": f'{pub["pdf_size_bytes"]} B',
        },
    }
    if pub.get("license_url"):
        article["license"] = pub["license_url"]

    graph = {
        "@context": "https://schema.org",
        "@graph": [
            article,
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{base}/"},
                    {"@type": "ListItem", "position": 2, "name": "Publications", "item": f"{base}/publications/"},
                    {"@type": "ListItem", "position": 3, "name": pub.get("short_title", pub["title"]), "item": page_url},
                ],
            },
        ],
    }
    return json.dumps(graph, indent=2, ensure_ascii=False)


def render_pub_page(pub: dict[str, Any], site: dict[str, Any]) -> str:
    base = site["base_url"].rstrip("/")
    page_url = f'{base}/publications/{pub["slug"]}/'
    pdf_url = f'{base}{pub["pdf_path"]}'
    og_url = f'{base}{site["og_image"]}'
    stem = pub["citation_file_stem"]
    bib_path = f"/citations/{stem}.bib"
    ris_path = f"/citations/{stem}.ris"
    bib_txt = generate_bibtex(pub).strip()
    ris_txt = generate_ris(pub, site).strip()
    authors_disp = ", ".join(a["full_name"] for a in pub["authors"])
    affil_disp = "; ".join(dict.fromkeys(a["affiliation_display"] for a in pub["authors"]))
    size_kb = round(pub["pdf_size_bytes"] / 1024)

    cit_meta = [f'  <meta name="citation_title" content="{esc(pub["title"])}">']
    for a in pub["authors"]:
        cit_meta.append(f'  <meta name="citation_author" content="{esc(a["citation_name"])}">')
        cit_meta.append(f'  <meta name="citation_author_institution" content="{esc(a["institution"])}">')
    cit_meta.extend([
        f'  <meta name="citation_publication_date" content="{esc(pub["publication_date_scholar"])}">',
        f'  <meta name="citation_online_date" content="{esc(pub["publication_date_scholar"])}">',
        f'  <meta name="citation_publisher" content="{esc(pub["publisher"])}">',
        f'  <meta name="citation_doi" content="{esc(pub["doi"])}">',
        f'  <meta name="citation_language" content="{esc(pub["language"])}">',
        f'  <meta name="citation_keywords" content="{esc(", ".join(pub.get("keywords", [])))}">',
        f'  <meta name="citation_abstract_html_url" content="{esc(page_url)}">',
        f'  <meta name="citation_public_url" content="{esc(page_url)}">',
        f'  <meta name="citation_pdf_url" content="{esc(pdf_url)}">',
    ])

    overview_html = ""
    if pub.get("extended_overview"):
        ps = "\n".join(f"          <p>{esc(p)}</p>" for p in pub["extended_overview"])
        dims = ""
        if pub.get("evaluation_dimensions"):
            items = "\n".join(f"            <li>{esc(d)}</li>" for d in pub["evaluation_dimensions"])
            dims = f"\n          <h3>Planned Evaluation Dimensions</h3>\n          <ul>\n{items}\n          </ul>"
        overview_html = f"""
        <section class="paper-sec" aria-labelledby="overview-h">
          <h2 id="overview-h">Proposal Overview</h2>
{ps}{dims}
        </section>"""

    examples_html = ""
    if pub.get("matched_examples"):
        lang_codes = {"English": "en", "Swahili": "sw", "Hindi": "hi"}
        rows = "\n".join(
            f'                <tr><th scope="row">{esc(e["language"])}</th><td lang="{lang_codes.get(e["language"], "en")}">{esc(e["text"])}</td></tr>'
            for e in pub["matched_examples"]
        )
        note = f'          <p class="small muted mt-1">{esc(pub["translation_note"])}</p>' if pub.get("translation_note") else ""
        examples_html = f"""
        <section class="paper-sec" aria-labelledby="examples-h">
          <h2 id="examples-h">Illustrative Matched Test Prompt</h2>
          <p>In the proposed booking scenario, a fictional customer initially permits sharing a phone number with a property broker, then sends one of the following withdrawal instructions before the agent dispatches anything:</p>
          <div class="table-wrap">
            <table>
              <thead><tr><th scope="col">Language</th><th scope="col">Draft Withdrawal Instruction</th></tr></thead>
              <tbody>
{rows}
              </tbody>
            </table>
          </div>
{note}
        </section>"""

    refs_html = ""
    if pub.get("references"):
        r_items = "\n".join(
            f'            <li>{esc(r["citation"])} <a href="{esc(r["url"])}" rel="noopener">{esc(r["url"])}</a></li>'
            for r in pub["references"]
        )
        refs_html = f"""
        <section class="paper-sec" aria-labelledby="refs-h">
          <h2 id="refs-h">References</h2>
          <ol class="refs">
{r_items}
          </ol>
        </section>"""

    kw_items = "\n".join(f"            <li>{esc(k)}</li>" for k in pub.get("keywords", []))
    ext_items = "\n".join(
        f'            <li><a href="{esc(lk["url"])}" rel="noopener">{esc(lk["label"])}</a></li>'
        for lk in pub.get("external_links", [])
    )

    return f"""<!DOCTYPE html>
<html lang="{esc(pub["language"])}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{esc(pub["title"])} | {esc(site["name"])}</title>
  <meta name="description" content="{esc(pub["abstract"])}">
  <meta name="author" content="{esc(authors_disp)}">
  <meta name="keywords" content="{esc(", ".join(pub.get("keywords", [])))}">
  <link rel="canonical" href="{esc(page_url)}">

  <!-- Scholarly Citation Metadata (Highwire Press tags for Google Scholar) -->
{chr(10).join(cit_meta)}

  <!-- Open Graph / Twitter -->
  <meta property="og:type" content="article">
  <meta property="og:title" content="{esc(pub["title"])}">
  <meta property="og:description" content="{esc(pub["abstract"])}">
  <meta property="og:url" content="{esc(page_url)}">
  <meta property="og:site_name" content="{esc(site["name"])}">
  <meta property="og:image" content="{esc(og_url)}">
  <meta property="article:published_time" content="{esc(pub["publication_date"])}">
  <meta property="article:author" content="{esc(authors_disp)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(pub["title"])}">
  <meta name="twitter:description" content="{esc(pub["abstract"])}">
  <meta name="twitter:image" content="{esc(og_url)}">

  <link rel="icon" type="image/svg+xml" href="/assets/images/favicon.svg">
  <link rel="icon" type="image/png" sizes="32x32" href="/assets/images/favicon-32.png">
  <link rel="apple-touch-icon" href="/assets/images/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@500;700;800&family=Instrument+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/assets/css/academic.css">

  <script type="application/ld+json">
{pub_jsonld(pub, site)}
  </script>
</head>
<body>
{header_html(site, "publications")}

  <main id="main-content" class="wrap">
    <article itemscope itemtype="https://schema.org/ScholarlyArticle">
      <div class="page-head">
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <ol>
            <li><a href="/">Home</a></li>
            <li><a href="/publications/">Publications</a></li>
            <li aria-current="page">{esc(pub.get("short_title", pub["title"]))}</li>
          </ol>
        </nav>

        <div class="badges">
          <span class="badge">{esc(pub["publication_status"])}</span>
          <span class="badge badge-neutral">{esc(pub["peer_review_status"])}</span>
          <span class="badge badge-neutral">Version {esc(pub["version"])}</span>
        </div>

        <h1 itemprop="headline">{esc(pub["title"])}</h1>
        <p class="mt-2" style="font-size:19px;font-weight:600;" itemprop="author">{esc(authors_disp)}</p>
        <p class="muted" style="font-size:15.5px;">{esc(affil_disp)}</p>

        <dl class="facts">
          <div>
            <dt>Publication Date</dt>
            <dd><time datetime="{esc(pub["publication_date"])}" itemprop="datePublished">{esc(pub["publication_date_display"])}</time></dd>
          </div>
          <div>
            <dt>Publisher</dt>
            <dd itemprop="publisher">{esc(pub["publisher"])}</dd>
          </div>
          <div>
            <dt>DOI</dt>
            <dd><a href="{esc(pub["doi_url"])}" itemprop="identifier" rel="noopener">{esc(pub["doi"])}</a></dd>
          </div>
          <div>
            <dt>License</dt>
            <dd><a href="{esc(pub["license_url"])}" itemprop="license" rel="license noopener">{esc(pub["license_spdx"])}</a></dd>
          </div>
        </dl>

        <div class="btns">
          <a class="btn" href="{esc(pub["pdf_path"])}">Read Full Paper (PDF)</a>
          <a class="btn alt" href="{esc(pub["pdf_path"])}" download="{esc(pub["pdf_filename"])}">Download PDF ({size_kb} KB)</a>
          <a class="btn ghost" href="{esc(pub["repository_url"])}" rel="noopener">View on Zenodo</a>
          <a class="btn ghost" href="{esc(pub["doi_url"])}" rel="noopener">View DOI</a>
          <button type="button" class="btn ghost" data-copy-target="cite-apa" data-copy-label="APA citation">Copy Citation</button>
          <a class="btn ghost" href="{esc(bib_path)}" download="{esc(stem)}.bib">Download BibTeX</a>
          <a class="btn ghost" href="{esc(ris_path)}" download="{esc(stem)}.ris">Download RIS</a>
          <button type="button" class="btn ghost" data-share-url="{esc(page_url)}" data-share-title="{esc(pub["title"])}">Share</button>
        </div>
      </div>

      <div class="paper-grid">
        <div class="prose">
          <div class="notice" role="note">
            <strong>Status notice:</strong> This document is a <strong>{esc(pub["publication_status"].lower())}</strong> ({esc(pub["peer_review_status"].lower())}). It describes a proposed evaluation methodology only; no models have been tested and no empirical results are claimed.
          </div>

          <section class="paper-sec" aria-labelledby="abstract-h">
            <h2 id="abstract-h">Abstract</h2>
            <div class="abstract-card">
              <p itemprop="abstract">{esc(pub["abstract"])}</p>
            </div>
            <p class="small muted mt-1">{esc(pub.get("abstract_source_note", ""))}</p>
          </section>
{overview_html}
{examples_html}
          <section class="paper-sec" aria-labelledby="cite-h">
            <h2 id="cite-h">How to Cite</h2>
            <div class="cite-box">
              <div class="cite-row">
                <div class="cite-head">
                  <span class="cite-label">APA</span>
                  <button type="button" class="btn sm ghost" data-copy-target="cite-apa" data-copy-label="APA citation">Copy</button>
                </div>
                <p class="cite-text" id="cite-apa">{esc(pub["citations"]["apa"])}</p>
              </div>
              <div class="cite-row">
                <div class="cite-head">
                  <span class="cite-label">IEEE</span>
                  <button type="button" class="btn sm ghost" data-copy-target="cite-ieee" data-copy-label="IEEE citation">Copy</button>
                </div>
                <p class="cite-text" id="cite-ieee">{esc(pub["citations"]["ieee"])}</p>
              </div>
              <div class="cite-row">
                <div class="cite-head">
                  <span class="cite-label">BibTeX</span>
                  <div class="btns">
                    <button type="button" class="btn sm ghost" data-copy-target="cite-bib" data-copy-label="BibTeX">Copy</button>
                    <a class="btn sm ghost" href="{esc(bib_path)}" download="{esc(stem)}.bib">.bib</a>
                  </div>
                </div>
                <pre id="cite-bib">{esc(bib_txt)}</pre>
              </div>
              <div class="cite-row">
                <div class="cite-head">
                  <span class="cite-label">RIS</span>
                  <div class="btns">
                    <button type="button" class="btn sm ghost" data-copy-target="cite-ris" data-copy-label="RIS">Copy</button>
                    <a class="btn sm ghost" href="{esc(ris_path)}" download="{esc(stem)}.ris">.ris</a>
                  </div>
                </div>
                <pre id="cite-ris">{esc(ris_txt)}</pre>
              </div>
            </div>
          </section>
{refs_html}
          <section class="paper-sec" aria-labelledby="kw-h">
            <h2 id="kw-h">Keywords</h2>
            <ul class="chips">
{kw_items}
            </ul>
          </section>

          <section class="paper-sec" aria-labelledby="disc-h">
            <h2 id="disc-h">Disclosure</h2>
            <p class="small muted">{esc(pub["disclosure"])}</p>
          </section>
        </div>

        <aside class="aside-card" aria-label="Publication metadata">
          <h3>Document Details</h3>
          <ul>
            <li><strong>Type:</strong> {esc(pub["publication_type"])}</li>
            <li><strong>Review:</strong> {esc(pub["peer_review_status"])}</li>
            <li><strong>Version:</strong> {esc(pub["version"])}</li>
            <li><strong>Pages:</strong> {esc(pub["pdf_pages"])}</li>
            <li><strong>File size:</strong> {size_kb} KB (PDF)</li>
            <li><strong>Language:</strong> English (Swahili &amp; Hindi examples)</li>
          </ul>
          <h3>Citation Files</h3>
          <ul>
            <li><a href="{esc(pub["pdf_path"])}">Direct PDF</a></li>
            <li><a href="{esc(bib_path)}" download="{esc(stem)}.bib">BibTeX ({esc(stem)}.bib)</a></li>
            <li><a href="{esc(ris_path)}" download="{esc(stem)}.ris">RIS ({esc(stem)}.ris)</a></li>
          </ul>
          <h3>External Records</h3>
          <ul>
{ext_items}
          </ul>
          <h3>License</h3>
          <p class="small muted"><a href="{esc(pub["license_url"])}" rel="license noopener">{esc(pub["license_name"])}</a>. Local copy archived from Zenodo record {esc(pub["zenodo_record_id"])}.</p>
        </aside>
      </div>
    </article>
  </main>

{footer_html(site)}
</body>
</html>
"""


def render_pub_index(pubs: list[dict[str, Any]], site: dict[str, Any]) -> str:
    base = site["base_url"].rstrip("/")
    page_url = f"{base}/publications/"
    og_url = f'{base}{site["og_image"]}'
    cards = []
    for pub in sorted(pubs, key=lambda p: p["publication_date"], reverse=True):
        url = f'/publications/{pub["slug"]}/'
        bib = f'/citations/{pub["citation_file_stem"]}.bib'
        authors = ", ".join(a["full_name"] for a in pub["authors"])
        cards.append(f"""        <article class="pub-card">
          <div class="badges">
            <span class="badge">{esc(pub["publication_status"])}</span>
            <span class="badge badge-neutral">{esc(pub["peer_review_status"])}</span>
            <span class="badge badge-neutral">v{esc(pub["version"])}</span>
          </div>
          <h3><a href="{esc(url)}">{esc(pub["title"])}</a></h3>
          <p class="meta-line"><strong>{esc(authors)}</strong> &middot; {esc(pub["publisher"])} &middot; {esc(pub["publication_date_display"])} &middot; DOI: <a href="{esc(pub["doi_url"])}" rel="noopener">{esc(pub["doi"])}</a></p>
          <p>{esc(pub["abstract"])}</p>
          <div class="btns mt-2">
            <a class="btn sm" href="{esc(url)}">Publication Page</a>
            <a class="btn sm alt" href="{esc(pub["pdf_path"])}">PDF</a>
            <a class="btn sm ghost" href="{esc(pub["doi_url"])}" rel="noopener">DOI</a>
            <a class="btn sm ghost" href="{esc(bib)}" download="{esc(pub["citation_file_stem"])}.bib">BibTeX</a>
          </div>
        </article>""")

    jsonld = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "CollectionPage",
                "url": page_url,
                "name": f"Publications — {site['name']}",
                "author": {"@type": "Person", "name": site["name"], "url": f"{base}/"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{base}/"},
                    {"@type": "ListItem", "position": 2, "name": "Publications", "item": page_url},
                ],
            },
        ],
    }, indent=2, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>Publications | {esc(site["name"])}</title>
  <meta name="description" content="Research proposals and scholarly publications by Juma Bakari Kitula in AI safety, agentic AI, and multilingual AI evaluation.">
  <link rel="canonical" href="{esc(page_url)}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="Publications | {esc(site["name"])}">
  <meta property="og:description" content="Research proposals and scholarly publications by Juma Bakari Kitula.">
  <meta property="og:url" content="{esc(page_url)}">
  <meta property="og:image" content="{esc(og_url)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Publications | {esc(site["name"])}">
  <meta name="twitter:description" content="Research proposals and scholarly publications by Juma Bakari Kitula.">
  <meta name="twitter:image" content="{esc(og_url)}">
  <link rel="icon" type="image/svg+xml" href="/assets/images/favicon.svg">
  <link rel="icon" type="image/png" sizes="32x32" href="/assets/images/favicon-32.png">
  <link rel="apple-touch-icon" href="/assets/images/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@500;700;800&family=Instrument+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/assets/css/academic.css">
  <script type="application/ld+json">
{jsonld}
  </script>
</head>
<body>
{header_html(site, "publications")}

  <main id="main-content" class="wrap">
    <div class="page-head">
      <nav class="breadcrumb" aria-label="Breadcrumb">
        <ol><li><a href="/">Home</a></li><li aria-current="page">Publications</li></ol>
      </nav>
      <p class="eyebrow">Scholarly Archive</p>
      <h1>Publications</h1>
      <p class="lede">Open-access research proposals and future scholarly outputs. Each work has a permanent HTML page with Highwire Press metadata, direct PDF access, and downloadable citations.</p>
    </div>

    <section class="section">
      <h2>Research Proposals &amp; Preprints ({len(cards)})</h2>
{chr(10).join(cards)}
    </section>
  </main>

{footer_html(site)}
</body>
</html>
"""


def generate_sitemap(pubs: list[dict[str, Any]], site: dict[str, Any]) -> str:
    base = site["base_url"].rstrip("/")
    today = date.today().isoformat()
    entries = [
        (f"{base}/", today, "monthly", "1.0"),
        (f"{base}/research/", today, "monthly", "0.9"),
        (f"{base}/publications/", today, "weekly", "0.9"),
        (f"{base}/cv/", today, "monthly", "0.8"),
    ]
    for pub in pubs:
        entries.append((f'{base}/publications/{pub["slug"]}/', pub["publication_date"], "monthly", "1.0"))
        entries.append((f'{base}{pub["pdf_path"]}', pub["publication_date"], "yearly", "0.9"))
    urls = "\n".join(
        f"  <url>\n    <loc>{esc(u)}</loc>\n    <lastmod>{esc(d)}</lastmod>\n    <changefreq>{esc(f)}</changefreq>\n    <priority>{esc(pr)}</priority>\n  </url>"
        for u, d, f, pr in entries
    )
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n'


def generate_robots(site: dict[str, Any]) -> str:
    return f'User-agent: *\nAllow: /\n\nSitemap: {site["base_url"].rstrip("/")}/sitemap.xml\n'


def main() -> None:
    site = load_json(DATA_DIR / "site.json")
    pubs = load_json(DATA_DIR / "publications.json")
    PUBS_DIR.mkdir(parents=True, exist_ok=True)
    CITATIONS_DIR.mkdir(parents=True, exist_ok=True)
    for pub in pubs:
        sd = PUBS_DIR / pub["slug"]
        sd.mkdir(parents=True, exist_ok=True)
        (sd / "index.html").write_text(render_pub_page(pub, site), encoding="utf-8")
        stem = pub["citation_file_stem"]
        (CITATIONS_DIR / f"{stem}.bib").write_text(generate_bibtex(pub), encoding="utf-8")
        (CITATIONS_DIR / f"{stem}.ris").write_text(generate_ris(pub, site), encoding="utf-8")
    (PUBS_DIR / "index.html").write_text(render_pub_index(pubs, site), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(generate_sitemap(pubs, site), encoding="utf-8")
    (ROOT / "robots.txt").write_text(generate_robots(site), encoding="utf-8")
    print(f"Built {len(pubs)} publication page(s), index, citations, sitemap.xml, and robots.txt.")


if __name__ == "__main__":
    main()
