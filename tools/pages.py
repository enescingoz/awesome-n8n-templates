"""Render static, crawlable GitHub Pages with an optional client-side filter."""

import json
import re
from html import escape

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

# Practical checks specific to the task, shown alongside the workflows.
GUIDES = {
    "ai-agents": (
        "How do I test an AI agent before giving it tools?",
        "Start with a read-only tool and a question with a known answer. Inspect the tool input and output in the execution log. Add any write action only after testing a request that should be declined or sent for approval.",
    ),
    "knowledge-search": (
        "How do I check whether the right documents are retrieved?",
        "Index a small set of documents with distinct facts. Ask for one fact, inspect the passages returned by the retriever and compare them with the answer. Try another question that has no answer in the files.",
    ),
    "email": (
        "How can I test inbox automation without sending replies?",
        "Connect a test mailbox and limit the trigger to a test label or folder. Replace outbound email with a draft, then check the recipient, thread and attachment handling before enabling delivery.",
    ),
    "messaging": (
        "How do I keep bot tests out of live channels?",
        "Use a private test channel and a dedicated bot. Confirm the destination chat ID, then send one message and check that the bot does not process its own reply as another incoming message.",
    ),
    "marketing": (
        "How can I review content before publishing?",
        "Route generated content to a draft or review queue. Check the destination account, links, time zone and media preview. Try a rejected draft and confirm that no publishing node runs.",
    ),
    "media": (
        "How do I test a media pipeline with a small budget?",
        "Begin with one short clip or a low-resolution sample. Confirm that the workflow waits for the render to finish before downloading it. Check how retries affect the number of paid requests.",
    ),
    "sales-crm": (
        "How do I avoid duplicate contacts?",
        "Test a new lead and then replay the same event. Compare the lookup field with your CRM's matching rules. Confirm that the second run updates the original record and skips repeat notifications.",
    ),
    "ecommerce": (
        "How can I check inventory alerts?",
        "Try a test SKU with stock above the alert threshold, then set it below the threshold. Repeat the same event to check for duplicate alerts. Keep order fulfillment disconnected during testing.",
    ),
    "documents": (
        "How do I validate extracted fields?",
        "Compare a clean sample, a scan and a file missing a required field. Check the parsed values against the source and route ambiguous results to a review queue before writing to another system.",
    ),
    "finance": (
        "How do I test reconciliation without moving money?",
        "Use fictional invoices and a sandbox account. Include a duplicate invoice number, a partial payment and different currencies. Compare totals with the sample ledger and keep payment actions disabled.",
    ),
    "research": (
        "How can I keep a research digest traceable?",
        "Retain the source URL, publication date and retrieval time for each item. Run the same feed twice to check deduplication, then compare a summary with its original source.",
    ),
    "devops": (
        "How do I check an alert before using it on a server?",
        "Use a staging endpoint and a private notification channel. Simulate a timeout and a recovery. Check retry limits, alert grouping and recovery messages before connecting production systems.",
    ),
    "productivity": (
        "How do I test calendar and scheduling workflows?",
        "Use a separate calendar. Create, reschedule and cancel one sample event. Check time zones, reminders and duplicate invitations before inviting other people.",
    ),
    "data-sync": (
        "How do I verify a sync across two systems?",
        "Start with a small table containing a new row, a changed row and a duplicate. Run the workflow twice. Compare record IDs and row counts at both ends before permitting deletions.",
    ),
    "recruiting": (
        "How can I test hiring workflows with fictional data?",
        "Use sample roles and invented candidate profiles. Check that missing fields reach a reviewer and that duplicate applications stay linked. Keep hiring decisions and candidate communication under human review.",
    ),
    "customer-support": (
        "How do I verify escalation rules?",
        "Test a routine question, an ambiguous request and an urgent issue. Verify the queue, priority and handoff notes for each case. Keep replies in draft until the routing works as expected.",
    ),
    "security": (
        "How do I check what leaves the workflow?",
        "Use synthetic records and a private test destination. Inspect the output of each node and the execution history for unredacted fields before connecting real alerts or sensitive documents.",
    ),
}


EXAMPLES = [
    (
        "workflows/data-sync/guard-row-keys-and-conflicting-duplicates-before-google-sheets-import.json",
        "Check for duplicates before a Google Sheets import",
        "Only n8n. The sample rows are built in.",
        "Run manually. Three rows should become two. The demo does not write to Sheets.",
    ),
    (
        "workflows/research/rss-to-telegram-digest.json",
        "Send Hacker News posts to Telegram",
        "A Telegram bot and a test chat ID",
        "Set a private chat ID and preview up to five posts with the manual trigger. For recurring delivery, add a schedule and filter out links already sent.",
    ),
    (
        "workflows/email/auto-label-incoming-gmail-messages-with-ai-nodes.json",
        "Label Gmail messages with AI",
        "Gmail OAuth, an OpenAI API key and matching Gmail labels",
        "Use a test mailbox. Check the suggested labels before enabling the final step that changes the message.",
    ),
]

REF = "https://n8n.partnerlinks.io/h1pwwf5m4toe"
NOTE = "<small>* Referral link — this project receives a commission on eligible purchases.</small>"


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
            starts = " / ".join(row["triggers"])
            url = f'{repo}/blob/main/{row["path"]}'
            credentials = ", ".join(map(escape, row["credential_types"])) or "None listed"
            checks = []
            if row["triggers"] == ["other"]:
                checks.append("No recognized active trigger. Check how the workflow starts.")
            if "n8n-nodes-base.httpRequest" in row["types"]:
                checks.append("Check HTTP destinations and authentication.")
            if "n8n-nodes-base.executeCommand" in row["types"]:
                checks.append("Review shell commands and host permissions.")
            if "n8n-nodes-base.code" in row["types"]:
                checks.append("Inspect the Code nodes before running.")
            details = (
                "<details><summary>Setup and node types</summary>"
                f"<p>Credential types in this export: <code>{credentials}</code>. "
                "Other accounts or API keys may still be needed.</p>"
                + (f'<p>{" ".join(checks)}</p>' if checks else "")
                + f'<p>Node types: <code>{escape(", ".join(row["types"]))}</code></p></details>'
            )
            items.append(
                f'<article id="{row["page"].split("#")[1]}"><h3><a href="{url}">{title}</a></h3>'
                f'<p>{escape(row["description"])}</p><small>{starts} · {row["nodes"]} nodes · '
                f'<a href="{row["url"]}" aria-label="Raw JSON for {title}">Raw JSON</a> · <a href="{row["page"]}" aria-label="Permalink for {title}">Permalink</a></small>{details}</article>'
            )
        return "\n".join(items)

    search = """<div id="filter" hidden>
<label for="query">Search workflows</label>
<input type="search" id="query" placeholder="Search apps, tasks or credential types" autocomplete="off">
<label for="trigger">Trigger</label>
<select id="trigger"><option value="">All triggers</option>"""
    kinds = sorted({t for r in entries for t in r["triggers"]})
    search += "".join(f'<option value="{k}">{k.capitalize()}</option>' for k in kinds)
    search += '</select><output id="matches" aria-live="polite"></output></div>'
    search += f'\n<script defer src="{site}/catalog.js"></script>'
    guide = f"""<h2 id="import">How to import an n8n workflow</h2>
<ol>
<li>Open your n8n instance or <a rel="sponsored" href="{REF}">start an n8n Cloud trial</a>.<br>{NOTE}</li>
<li>Open the workflow on GitHub and download the raw JSON file.</li>
<li>In the n8n editor menu, choose <strong>Import from File</strong>. Keep the workflow inactive.</li>
<li>Inspect code, destinations, community nodes and model versions. Add your own credentials and test with sample data before activating.</li>
</ol>"""
    nav = []
    views = [("categories", k, v) for k, v in selection.items()]
    views.extend(("tasks", k, v) for k, v in groups.items())
    for section, slug, rows in views:
        url = f"{site}/{section}/{slug}.html"
        if section == "tasks":
            label = names[slug]
            intro = f"{len(rows)} n8n workflow templates for {label}. {TOPICS[slug]}"
            question, answer = GUIDES[slug]
            context = f"<h2>{escape(question)}</h2><p>{escape(answer)}</p>"
        else:
            label = VIEWS[slug][0]
            nav.append(f'<a href="{url}">{label} ({len(rows)})</a>')
            intro = f"Browse {len(rows)} n8n workflows for {label}. Compare triggers and node counts, inspect the workflow on GitHub or download the JSON file."
            related = sorted({r["category"] for r in rows})
            links = [f'<a href="{site}/tasks/{k}.html">{names[k]}</a>' for k in related]
            context = (
                '<details><summary>Related task guides</summary><p class="directory">'
                + "".join(links)
                + "</p></details>"
            )
        trigger_counts = [(t, sum(t in r["triggers"] for r in rows)) for t in kinds if t != "other"]
        breakdown = " · ".join(f"{t.capitalize()} ({n})" for t, n in trigger_counts if n)
        if breakdown:
            context += f"<p><strong>Triggers in this collection</strong> · {breakdown}</p>"
        path = f"docs/{section}/{slug}.md"
        body = f"""<nav class="breadcrumb"><a href="{site}/">All workflows</a> / {label}</nav>
<h1>{label} workflows for n8n</h1>
<p>{intro}</p>
{context}
<p><a href="#import">How to import these workflows</a></p>
{search}
<section class="list">
{listing(rows)}
</section>
{guide}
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
                    {"@type": "ListItem", "position": i, "name": r["title"], "url": r["page"]}
                    for i, r in enumerate(rows, 1)
                ],
            },
        }
        result[path] = page(f"{label} | {len(rows)} n8n workflows", intro, date, body, schema)

    topics = "".join(f'<a href="#{k}">{names[k]} ({len(rows)})</a>' for k, rows in groups.items())
    contents = "\n".join(
        f'<section id="{k}" class="list"><h2>{names[k]} ({len(rows)})</h2>'
        f'<p>{TOPICS[k]} <a href="{site}/tasks/{k}.html">{names[k]} guide</a></p>\n{listing(rows)}\n<a href="#browse">Back to search</a></section>'
        for k, rows in groups.items()
    )
    by_path = {r["path"]: r for r in entries}
    examples = "".join(
        f'<li><a href="{by_path[path]["page"]}">{escape(name)}</a> · {by_path[path]["nodes"]} nodes'
        f'<p>{escape(setup.rstrip("."))}. {escape(test)}</p></li>'
        for path, name, setup, test in EXAMPLES
    )
    summary = f"Search {len(entries)} free n8n workflow templates by app, task or trigger. Download JSON to label Gmail messages, check Google Sheets data or send Telegram digests."
    body = f"""<h1>Free n8n workflow templates</h1>
<p>{summary}</p>
<p>Curated by <a href="https://github.com/enescingoz">Enes Cingoz</a> · Updated <time>{date}</time> · <a href="#examples">Starter examples</a> · <a href="#import">Import guide</a> · <a href="{site}/catalog.jsonl">JSON Lines</a></p>
<h2 id="browse">Find a workflow</h2>
{search}
<p class="directory">{topics}</p>
<details><summary>Browse by app or integration</summary><p class="directory">{"".join(nav)}</p>
<p>These views overlap. A workflow that reads Gmail and writes to Sheets appears under both apps.</p></details>
<h2 id="examples">Which n8n workflow can I try without API keys?</h2>
<p>Start with the duplicate checker. It runs on sample data inside n8n. The other two examples connect to external services.</p>
<ul>{examples}</ul>
{guide}
<h2>Can I run these workflows for free?</h2>
<p>The files are free to download. You can self-host n8n. Some integrations require paid APIs, community nodes or a particular version of n8n.</p>
<h2>Which examples work in the cloud?</h2>
<p>Review the node list before importing into n8n Cloud. Shell commands and local files may require a self-hosted setup.</p>
<p>The catalog counts distinct exports. Node counts exclude sticky notes. Older examples may reference retired services. See <a href="{repo}">GitHub</a> for translations, license information and contributions.</p>
{contents}"""
    schema = {
        "@type": "Dataset",
        "name": "Awesome n8n Templates",
        "url": site + "/",
        "description": summary,
        "sameAs": repo,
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
