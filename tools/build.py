"""Generate the repository catalog. Uses only the Python standard library."""

import argparse
import collections
import csv
import datetime
import hashlib
import html
import json
import os
import re
import sys
from urllib.error import URLError

from contributors import avatars, profiles
from pathlib import Path

from labels import COPY, CTA, NAMES, TOPICS, TRIGGERS
from pages import EXAMPLES, REF, render_pages

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/enescingoz/awesome-n8n-templates"
RAW = "https://raw.githubusercontent.com/enescingoz/awesome-n8n-templates/main/"
SITE = "https://enescingoz.github.io/awesome-n8n-templates"
START = {
    "manualTrigger": "manual",
    "start": "manual",
    "scheduleTrigger": "schedule",
    "cron": "schedule",
    "interval": "schedule",
    "webhook": "webhook",
    "chatTrigger": "chat",
    "manualChatTrigger": "chat",
    "formTrigger": "form",
    "executeWorkflowTrigger": "subworkflow",
    "errorTrigger": "error",
}


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def inventory():
    files = {f.as_posix() for f in Path("workflows").rglob("*.json")}
    entries = read_csv("workflows/catalog.csv")
    seen = {}
    node_counts = collections.Counter()
    for row in entries:
        path = row["path"]
        if path not in files or not re.fullmatch(r"workflows/[a-z-]+/[a-z0-9-]+\.json", path):
            raise ValueError(f"Missing, repeated or invalid path: {path}")
        files.remove(path)
        topic = path.split("/")[1]
        if topic not in TOPICS or not row["title"].strip() or not row["description"].strip():
            raise ValueError(f"Check metadata for {path}")
        obj = json.loads(Path(path).read_bytes())
        if (
            not isinstance(obj.get("nodes"), list)
            or not obj["nodes"]
            or not isinstance(obj.get("connections"), dict)
        ):
            raise ValueError(f"Expected an n8n workflow in {path}")
        digest = hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()
        if digest in seen:
            raise ValueError(f"Duplicate exports: {path} and {seen[digest]}")
        seen[digest] = path
        nodes = [n for n in obj["nodes"] if n["type"] != "n8n-nodes-base.stickyNote"]
        kinds = sorted({n["type"] for n in nodes})
        node_counts.update(kinds)
        starts = set()
        for node in nodes:
            k = node["type"].split(".")[-1]
            if not node.get("disabled") and (
                k in START or k.lower().endswith("trigger") or k == "emailReadImap"
            ):
                starts.add(START.get(k, "event"))
        row.update(
            category=topic,
            page=f"{SITE}/tasks/{topic}.html#workflow-{topic}-{Path(path).stem}",
            nodes=len(nodes),
            types=kinds,
            credential_types=sorted({key for n in nodes for key in (n.get("credentials") or {})}),
            url=RAW + path,
            triggers=[t for t in TRIGGERS if t in starts] or ["other"],
        )
    if files:
        raise ValueError(f"Missing catalog rows: {sorted(files)}")
    return sorted(entries, key=lambda x: x["title"].casefold()), node_counts


def cell(value):
    return (
        html.escape(value, quote=False)
        .replace("|", "&#124;")
        .replace("[", "&#91;")
        .replace("]", "&#93;")
        .replace("*", "&#42;")
        .replace("`", "&#96;")
    )


def table(headers):
    return ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]


def section(text, key, content):
    marker = f"<!-- {key} -->"
    end = f"<!-- /{key} -->"
    if text.count(marker) != 1:
        raise ValueError(f"Expected exactly one {marker}")
    before, after = text.split(marker)
    return before + marker + "\n" + content.strip() + "\n" + end + after.split(end)[-1]


def edition(lang):
    return "README.md" if lang == "en" else f"readmes/README-{lang}.md"


def readme(lang, groups, translations):
    text = Path(edition(lang)).read_text(encoding="utf8")
    en = lang == "en"
    prefix = "" if en else "../"
    _, _, _, fields, triggers = COPY[lang]
    workflow, category, description, trigger, nodes, total, _, heading, apps = fields.split("|")
    titles = NAMES[lang].split("|")
    if len(titles) != len(TOPICS):
        raise ValueError(f"Incomplete translation: {lang}")
    names = dict(zip(TOPICS, titles))
    labels = dict(zip(TRIGGERS, triggers.split("|")))
    count = sum(map(len, groups.values()))
    text = re.sub(r"badge/templates-\d+\+?-blue", f"badge/templates-{count}-blue", text)
    plural = {
        "ar": "الفئات",
        "de": "Kategorien",
        "es": "Categorías",
        "fr": "Catégories",
        "hi": "श्रेणियाँ",
        "it": "Categorie",
        "pt": "Categorias",
        "ru": "Категории",
        "tr": "Kategoriler",
    }
    if en:
        counts = f"<strong>{count} workflow templates</strong> · <strong>{len(groups)} categories</strong>"
        browse, search = "Browse by task", "Search the catalog"
    else:
        counts = f"<strong>{total}</strong> {count} · <strong>{plural.get(lang, category)}</strong> {len(groups)}"
        browse = heading
        search = {
            "ar": "ابحث في الفهرس",
            "de": "Katalog durchsuchen",
            "es": "Buscar en el catálogo",
            "fr": "Rechercher dans le catalogue",
            "hi": "कैटलॉग में खोजें",
            "id": "Cari di katalog",
            "it": "Cerca nel catalogo",
            "ja": "カタログを検索",
            "ko": "카탈로그 검색",
            "pt": "Pesquisar no catálogo",
            "ru": "Поиск по каталогу",
            "tr": "Katalogda ara",
            "zh": "搜索目录",
        }[lang]
    stats = (
        f'<p align="center">\n  {counts}<br>\n'
        f'  <a href="#catalog">{browse}</a> · <a href="{SITE}/">{search}</a>\n</p>'
    )
    text = section(text, "stats", stats)
    nav = [f"## {heading}", ""]
    if en:
        nav += [
            "[Import guide](#how-to-import-an-n8n-workflow) · [FAQ](#faq) · [Catalog CSV](workflows/catalog.csv) · [Machine-readable index](llms.txt) · [Contribute](CONTRIBUTING.md)",
            "",
            "Use **Ctrl+F** or **⌘F** to find Gmail, Google Sheets, OpenAI, Telegram, Slack or another service. Select a title to open its JSON export. Node counts exclude sticky notes.",
            "",
            "### Which n8n template should I try first?",
            "",
            "Choose a template by the accounts you already have. Each link opens the workflow JSON.",
            "",
            "| Example | What you need | First test |",
            "|---|---|---|",
            *[f"| [{name}]({path}) | {setup} | {test} |" for path, name, setup, test in EXAMPLES],
            "",
            "### Browse all categories",
            "",
            f"[Compare setup requirements]({SITE}/#examples) or browse [AI agents]({SITE}/tasks/ai-agents.html), [RAG chatbots]({SITE}/tasks/knowledge-search.html) and [email workflows]({SITE}/tasks/email.html).",
            "",
        ]
    else:
        nav += [
            f"[English](../README.md) · [CSV](../workflows/catalog.csv) · [JSONL](../docs/catalog.jsonl)",
            "",
        ]
    nav += table([category, total] + ([description] if en else []))
    body = ["## " + total, ""]
    for topic, entries in groups.items():
        label = names[topic]
        nav.append(
            f"| [{label}](#topic-{topic}) | {len(entries)} |"
            + (f" {TOPICS[topic]} |" if en else "")
        )
        body += [
            f'<a id="topic-{topic}"></a>',
            "",
            f"### {label} ({len(entries)})",
            "",
            *table([workflow, description if en else apps, trigger, nodes]),
        ]
        for row in entries:
            path = row["path"]
            title = f"[{cell(row['title'])}]({prefix}{path})"
            for extension, label in [(".md", "Notes"), (".LICENSE", "License")]:
                sidecar = Path(path).with_suffix(extension)
                if extension == ".LICENSE" and "magic-hour" in path:
                    sidecar = Path("workflows/media/magic-hour.LICENSE")
                if sidecar.is_file():
                    title += f" · [{label}]({prefix}{sidecar.as_posix()})"
            info = cell(row["description"]) if en else cell(services(row))
            if not en:
                translated = translations.get(path, {}).get(lang)
                if translated:
                    title += "<br>" + cell(translated)
            starts = ", ".join(labels[k] for k in row["triggers"])
            body.append(f"| {title} | {info} | {starts} | {row['nodes']} |")
        body += ["", CTA[lang], "", f"[↑ {heading}](#catalog)", ""]
    text = section(text, "catalog-nav", '<a id="catalog"></a>\n\n' + "\n".join(nav))
    text = section(text, "catalog-tables", "\n".join(body))
    if len(text.encode()) >= 500 * 1024 or text.count(REF) != 26:
        raise ValueError(f"Check size or referral links in {lang}")
    for paragraph in text.split("\n\n"):
        if REF in paragraph and "<small>*" not in paragraph:
            raise ValueError(f"Missing referral disclosure in {lang}")
    if re.search(r"(?im)^\**last updated:", text):
        raise ValueError(f"Remove the manual update date in {lang}")
    return "\n".join(l.rstrip() for l in text.splitlines()).strip() + "\n"


def services(row):
    brands = {
        "googleSheets": "Google Sheets",
        "gmail": "Gmail",
        "googleDrive": "Google Drive",
        "googleCalendar": "Google Calendar",
        "openAi": "OpenAI",
        "slack": "Slack",
        "telegram": "Telegram",
        "airtable": "Airtable",
        "notion": "Notion",
        "postgres": "PostgreSQL",
        "whatsApp": "WhatsApp",
        "microsoftOutlook": "Outlook",
        "discord": "Discord",
        "wordpress": "WordPress",
        "supabase": "Supabase",
        "microsoftExcel": "Excel",
        "hubspot": "HubSpot",
        "anthropic": "Anthropic",
        "googleGemini": "Gemini",
        "ollama": "Ollama",
        "qdrant": "Qdrant",
        "apify": "Apify",
        "stripe": "Stripe",
        "shopify": "Shopify",
        "redis": "Redis",
        "mongoDb": "MongoDB",
        "pinecone": "Pinecone",
        "youTube": "YouTube",
        "github": "GitHub",
        "linkedIn": "LinkedIn",
        "rssFeedRead": "RSS",
    }
    text = " ".join(row["types"] + [row["title"]]).lower()
    result = [
        label for key, label in brands.items() if key.lower() in text or label.lower() in text
    ]
    if not result:
        result = [
            name
            for key, name in (("httpRequest", "HTTP"), ("code", "Code"), ("agent", "AI Agent"))
            if any(k.endswith("." + key) for k in row["types"])
        ]
    return " · ".join(result[:4]) or "n8n"


def build(date):
    entries, counts = inventory()
    groups = {k: [r for r in entries if r["category"] == k] for k in TOPICS}
    translations = {r["path"]: r for r in read_csv("readmes/descriptions.csv")}
    out = {edition(lang): readme(lang, groups, translations) for lang in COPY}
    out["tools/nodes.json"] = (
        json.dumps(
            {
                "description": "Distinct workflow files using each node type, excluding sticky notes.",
                "total": len(counts),
                "nodes": [{"type": k, "templates": v} for k, v in sorted(counts.items())],
            },
            indent=2,
        )
        + "\n"
    )
    out["docs/catalog.jsonl"] = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in entries)
    out.update(render_pages(groups, entries, date, REPO, SITE))
    names = dict(zip(TOPICS, NAMES["en"].split("|")))
    lines = [
        "# Awesome n8n Templates",
        "",
        f"> {len(entries)} distinct n8n workflow JSON exports in {len(groups)} categories. Curated by Enes Cingoz. Updated {date}.",
        "",
        "## Find a workflow",
        "",
        f"- [Searchable catalog]({SITE}/) and [sitemap]({SITE}/sitemap.xml)",
        f"- [First workflow examples]({SITE}/#examples) with setup requirements and expected results.",
        f"- [Full catalog]({REPO}): workflow titles, descriptions, triggers, node counts and import instructions.",
        f"- [JSON Lines]({RAW}docs/catalog.jsonl): one record per workflow with node types, credential types referenced in the export (possibly incomplete), triggers, a page permalink and a raw JSON URL.",
        f"- [CSV]({RAW}workflows/catalog.csv): paths, titles and descriptions.",
        f"- [Path changes]({RAW}workflows/paths.csv): old paths mapped to current files.",
        "",
        "Each file is a starting point. Confirm model availability, node dependencies and costs. Inspect code and destinations before testing with sample data. Cite the specific workflow file when referring to an example.",
        "",
        "## Tasks",
        "",
    ]
    lines += [
        f"- [{names[k]}]({SITE}/tasks/{k}.html) ({len(rows)}): {TOPICS[k]}"
        for k, rows in groups.items()
    ]
    lines += ["", "## Languages", ""] + [
        f"- [{copy[0]}]({REPO}/blob/main/{edition(lang)})" for lang, copy in COPY.items()
    ]
    lines += [
        "",
        "## Attribution",
        "",
        f"- [Citation]({REPO}/blob/main/CITATION.cff)",
        f"- [Collection license]({REPO}/blob/main/LICENSE): CC BY 4.0. Check adjacent files for template-specific terms.",
    ]
    out["llms.txt"] = out["docs/llms.txt"] = "\n".join(lines) + "\n"
    return out


def verify_catalog(outputs):
    """Reject stale local links, missing rows and outdated migration targets."""
    expected = {path.as_posix() for path in Path("workflows").rglob("*.json")}
    for lang in COPY:
        filename = edition(lang)
        base = Path(filename).parent
        content = outputs[filename]
        anchors = set(re.findall(r'<a id="([^"]+)"', content))
        paths = []
        catalog = content.split("<!-- catalog-tables -->", 1)[1].split(
            "<!-- /catalog-tables -->", 1
        )[0]
        for line in catalog.splitlines():
            if line.startswith("| [") and ".json)" in line:
                link = re.search(r"\]\(([^)]+\.json)\)", line)
                if not link or line.count("|") != 5:
                    raise ValueError(f"Malformed table row in {filename}: {line[:60]}")
                paths.append(os.path.normpath(base / link[1]))
        if sorted(paths) != sorted(expected):
            raise ValueError(f"Workflow list differs in {filename}")
        for dest in re.findall(r'(?:\]\(|(?:href|src)=")([^)"]+)', content):
            if dest.startswith("#"):
                if dest.startswith(("#topic-", "#catalog")) and dest[1:] not in anchors:
                    raise ValueError(f"Broken anchor in {filename}: {dest}")
            elif not dest.startswith(("https://", "http://")) and not (base / dest).is_file():
                raise ValueError(f"Missing file in {filename}: {dest}")
    for row in read_csv("workflows/paths.csv"):
        if not Path(row["current"]).is_file():
            raise ValueError(f"Missing migration target: {row['current']}")


def main():
    os.chdir(ROOT)
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--date", type=datetime.date.fromisoformat, help="Catalog update date (YYYY-MM-DD)"
    )
    parser.add_argument(
        "--check", action="store_true", help="Check committed output without writing files"
    )
    args = parser.parse_args()
    if args.date:
        date = args.date
    elif args.check:
        date = datetime.date.fromisoformat(
            re.search(r'^last_modified_at: "([0-9-]+)"', Path("docs/index.md").read_text(), re.M)[1]
        )
    else:
        date = datetime.date.today()
    outputs = build(date.isoformat())
    cache = "tools/contributors.json"
    users = json.loads(Path(cache).read_text())
    if not args.check and not args.date:
        try:
            fresh = profiles()
            if not {uid for uid, _ in users}.issubset(uid for uid, _ in fresh):
                raise ValueError("Incomplete GitHub author list")
            users = fresh
        except (URLError, OSError, ValueError) as error:
            print(f"Keeping saved contributors ({error})", file=sys.stderr)
    outputs[cache] = json.dumps(users, indent=2) + "\n"
    grid = avatars(users)
    for language in COPY:
        filename = edition(language)
        outputs[filename] = section(outputs[filename], "avatars", grid)
        if len(outputs[filename].encode()) >= 500 * 1024:
            raise ValueError(f"README too large: {filename}")
    verify_catalog(outputs)
    changed = []
    for filename, text in outputs.items():
        path = Path(filename)
        if not path.exists() or path.read_bytes() != text.encode():
            changed.append(filename)
            if not args.check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(text.encode())
    if args.check and changed:
        raise SystemExit("Regenerate: " + ", ".join(changed))
    print(f"{len(outputs)} catalog files checked, {len(changed)} updated.")


if __name__ == "__main__":
    main()
