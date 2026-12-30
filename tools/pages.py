"""Render static, crawlable GitHub Pages with an optional client-side filter."""

import json
import re
from html import escape
from pathlib import Path

from labels import NAMES, TOPICS

# Keep published URLs useful even when an integration spans several task folders.
VIEWS = {
    "ai-research-rag": (
        "AI research and RAG",
        "knowledge-search|research",
        "vectorstore|pinecone|qdrant",
    ),
    "airtable": ("Airtable", "", "airtable"),
    "database-storage": (
        "Databases and storage",
        "data-sync",
        "postgres|mysql|mongodb|redis|supabase|sqlite|baserow",
    ),
    "devops-server-automation": ("DevOps and servers", "devops|security", "github|gitlab|docker"),
    "discord": ("Discord", "", "discord"),
    "forms-surveys": ("Forms and surveys", "", "formtrigger|typeform|survey|google forms|tally"),
    "gmail-email-automation": (
        "Gmail and email",
        "email",
        "gmail|emailreadimap|emailsend|microsoftoutlook|smtp",
    ),
    "google-drive-sheets": ("Google Drive and Sheets", "", r"google\s*(sheets?|drive)"),
    "hr-recruitment": ("HR and recruitment", "recruiting", "bamboohr|greenhouse|applicant"),
    "notion": ("Notion", "", "notion"),
    "openai-llms": (
        "OpenAI and language models",
        "ai-agents",
        "openai|lmchat|ollama|anthropic|gemini",
    ),
    "other-integrations": ("HTTP APIs and webhooks", "", "httprequest|webhook"),
    "pdf-document-processing": ("PDF and document processing", "documents", "pdf|llamaparse|ocr"),
    "slack": ("Slack", "", "slack"),
    "social-media": (
        "Social media",
        "",
        "linkedin|social media|twitter|instagram|facebook|tiktok|youtube|reddit|bluesky",
    ),
    "telegram-bots": ("Telegram", "", "telegram"),
    "whatsapp": ("WhatsApp", "", "whatsapp"),
    "wordpress": ("WordPress", "", "wordpress"),
}

REF = "https://n8n.partnerlinks.io/h1pwwf5m4toe"
NOTE = "<small>* Referral link — this project receives a commission on eligible purchases.</small>"
TRIAL = f'<a class="cta-button" rel="sponsored" href="{REF}">Start an n8n Cloud Trial</a><br>{NOTE}'


def page(title, description, date, body, schema):
    metadata = dict(title=title, description=description, last_modified_at=date, layout="default")
    front = "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n" for k, v in metadata.items())
    ld = json.dumps(dict(schema, **{"@context": "https://schema.org"}), ensure_ascii=False).replace(
        "<", "\\u003c"
    )
    return f'---\n{front}---\n{{% raw %}}\n<script type="application/ld+json">{ld}</script>\n\n{body}\n{{% endraw %}}\n'


def render_pages(groups, entries, date, repo, site):
    result = {}
    names = dict(zip(groups, NAMES["en"].split("|")))
    selection = {}
    for slug, (label, topics, pattern) in VIEWS.items():
        selection[slug] = [
            r
            for r in entries
            if r["category"] in topics.split("|")
            or re.search(pattern, " ".join([r["title"], *r["types"]]), re.I)
        ]

    def listing(rows):
        items = []
        for row in rows:
            title = escape(row["title"])
            tags = escape(" ".join(row["types"]))
            starts = " / ".join(row["triggers"])
            url = f'{repo}/blob/main/{row["path"]}'
            items.append(
                f'<article data-types="{tags}"><h3><a href="{url}">{title}</a></h3>'
                f'<p>{escape(row["description"])}</p><small>{starts} · {row["nodes"]} nodes · '
                f'<a href="{row["url"]}" aria-label="Raw JSON for {title}">Raw JSON</a></small></article>'
            )
        return "\n".join(items)

    search = """<div id="filter" hidden>
<label for="query">Search workflows</label>
<input type="search" id="query" placeholder="Try Telegram or invoices" autocomplete="off">
<label for="trigger">Trigger</label>
<select id="trigger"><option value="">All triggers</option>"""
    kinds = sorted({t for r in entries for t in r["triggers"]})
    search += "".join(f'<option value="{k}">{k.capitalize()}</option>' for k in kinds)
    search += '</select><output id="matches" aria-live="polite"></output></div>'
    search += f'\n<script defer src="{site}/catalog.js"></script>'
    guide = f"""<h2 id="import">How to import an n8n workflow</h2>
<ol>
<li>Open your own n8n instance or <a rel="sponsored" href="{REF}">sign up for n8n Cloud</a>.<br>{NOTE}</li>
<li>Open the workflow on GitHub and download the raw JSON file.</li>
<li>In the n8n editor menu, choose <strong>Import from File</strong>. Keep the workflow inactive.</li>
<li>Inspect code, destinations, community nodes and model versions. Add your own credentials and test with sample data before activating.</li>
</ol>"""
    nav = []
    for slug, rows in selection.items():
        label = VIEWS[slug][0]
        url = f"{site}/categories/{slug}.html"
        nav.append(f'<a href="{url}">{label} ({len(rows)})</a>')
        intro = f"Browse {len(rows)} n8n workflows for {label}. Compare triggers and node counts, inspect the workflow on GitHub or download the JSON file."
        # Preserve each page's original campaign wording.
        path = f"docs/categories/{slug}.md"
        cta = re.search(
            r">(Start an n8n Cloud Trial -- [^<]+)<",
            Path(path).read_text() if Path(path).exists() else "",
        )
        banner = TRIAL.replace(
            "Start an n8n Cloud Trial", cta[1] if cta else "Start an n8n Cloud Trial"
        )
        body = f"""<nav class="breadcrumb"><a href="{site}/">All workflows</a> / {label}</nav>
<h1>{label} workflows for n8n</h1>
<p>{intro}</p>
<p>{banner}</p>
{search}
<section class="list">
{listing(rows)}
</section>
{guide}
<p>{TRIAL}</p>
<p><a href="{site}/">Browse all tasks and integrations</a></p>"""
        schema = {
            "@type": "CollectionPage",
            "name": label + " workflows for n8n",
            "url": url,
            "dateModified": date,
            "description": intro,
            "mainEntity": {
                "@type": "ItemList",
                "numberOfItems": len(rows),
                "itemListElement": [
                    {"@type": "ListItem", "position": i, "name": r["title"], "url": r["url"]}
                    for i, r in enumerate(rows, 1)
                ],
            },
        }
        result[path] = page(f"{label} | {len(rows)} n8n workflows", intro, date, body, schema)

    topics = "".join(f'<a href="#{k}">{names[k]} ({len(rows)})</a>' for k, rows in groups.items())
    contents = "\n".join(
        f'<section id="{k}" class="list"><h2>{names[k]} ({len(rows)})</h2>'
        f'<p>{TOPICS[k]}</p>\n{listing(rows)}\n<a href="#browse">Back to search</a></section>'
        for k, rows in groups.items()
    )
    summary = f"Explore {len(entries)} n8n workflow templates in {len(groups)} categories. Find JSON examples for AI agents, Gmail, Telegram, sales, invoices and server monitoring."
    body = f"""<h1>Awesome n8n Templates</h1>
<p>{summary}</p>
<p>Curated by <a href="https://github.com/enescingoz">Enes Cingoz</a> · Updated <time>{date}</time> · <a href="#import">Import guide</a> · <a href="{site}/catalog.jsonl">JSON Lines</a></p>
<p>{TRIAL}</p>
<h2 id="browse">Find a workflow</h2>
{search}
<p class="directory">{topics}</p>
<details><summary>Browse by app or integration</summary><p class="directory">{"".join(nav)}</p>
<p>These views overlap. A workflow that reads Gmail and writes to Sheets appears under both apps.</p></details>
{guide}
<h2>Can I run these workflows for free?</h2>
<p>The files are free to download. You can self-host <a rel="sponsored" href="{REF}">n8n</a>. Some integrations require paid APIs, community nodes or a particular version of n8n.<br>{NOTE}</p>
<h2>Which examples work in the cloud?</h2>
<p>Review the node list before importing into <a rel="sponsored" href="{REF}">n8n Cloud</a>. Shell commands and local files may require a self-hosted setup.<br>{NOTE}</p>
<p>The catalog counts distinct exports. Node counts exclude sticky notes. Older examples may reference retired services. See <a href="{repo}">GitHub</a> for translations, license information and contributions.</p>
{contents}
<p>For hosted automation, check the <a rel="sponsored" href="{REF}">n8n Cloud trial</a> terms.<br>{NOTE}</p>
<p>{TRIAL}</p>"""
    schema = {
        "@type": "Dataset",
        "name": "Awesome n8n Templates",
        "url": site + "/",
        "description": summary,
        "creator": {
            "@type": "Person",
            "name": "Enes Cingoz",
            "url": "https://github.com/enescingoz",
        },
        "dateModified": date,
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "distribution": {
            "@type": "DataDownload",
            "contentUrl": site + "/catalog.jsonl",
            "encodingFormat": "application/jsonl",
        },
    }
    result["docs/index.md"] = page(
        f"{len(entries)} n8n workflow templates by task and app", summary, date, body, schema
    )
    return result
