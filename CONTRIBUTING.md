# Contributing n8n templates

Each contribution starts with an n8n export and one row in [the catalog](workflows/catalog.csv). The same data powers the English README, the [translated editions](readmes/), the [GitHub Pages site](docs/) and the machine-readable indexes.

## Add a workflow

1. Choose the [task](README.md#catalog) that best describes the outcome. A Telegram bot that sends payment reminders belongs in `finance`. A general Telegram bot belongs in `messaging`.
2. Save the export as `workflows/<category>/<short-name>.json`. Use lowercase ASCII letters, numbers and hyphens. Keep one export per workflow. Check for duplicates before adding another file.
3. Review every node. Remove secrets, account identifiers, live webhook destinations, personal data and pinned production examples. Use n8n credentials or clear placeholders. Keep new examples inactive. Test a copy with fictional data and describe the n8n version and results in the PR.
4. Add a row to `workflows/catalog.csv`. The columns are `path`, `title` and `description`. Use the exact relative path, a recognizable title and a short description of the input and result. Mention required community nodes, self-hosting or paid APIs when relevant. Quote CSV fields that contain commas. Use plain text without external links or advertising.
5. Preserve author attribution and license terms. Put any necessary notes or license beside the export using the same filename stem and a `.md` or `.LICENSE` extension. Do not submit work you lack permission to share.
6. Rebuild the catalog, inspect the diff and include all changed outputs in your pull request.

```sh
python3 tools/build.py
python3 tools/build.py --check
```

Use Python 3.9 or newer from the repository root. The builder uses the standard library. To reproduce a particular snapshot, pass `--date YYYY-MM-DD`. Normal builds refresh contributor avatars from public GitHub accounts linked to commits on main. Offline builds and builds with `--date` use the saved contributor list. The check command uses the catalog date in `docs/index.md` and the saved list without network access or file changes.

## Workflow quality

- Show what the workflow does with its input and where the result goes. A short workflow is welcome if it solves a real task. A trigger that only calls a vendor endpoint is insufficient.
- Include setup notes, a sample input and the expected result. Identify paid dependencies and explain which data leaves n8n. Never forward passwords, verification codes or private messages to a shared destination.
- Keep author credits and license notices. Leave sales pitches, upgrade prompts and unrelated backlinks out of node names, notes, metadata and request headers. Identify the actual client in HTTP requests where required.
- Describe only implemented behavior. An alert needs a delivery step. A filtered result in the execution log can be useful, but describe it as a filter.

## Editing documentation

- Edit introductory text, FAQs and guides outside the generated comment markers. The builder replaces the statistics, navigation and workflow tables.
- Category and trigger labels live in [tools/labels.py](tools/labels.py). Add optional translated summaries in [readmes/descriptions.csv](readmes/descriptions.csv), keyed by the workflow path. Keep the original title so readers can find the same export in any language.
- Use relative links to this repository. Preserve existing referral URLs, disclosures, language links, banners and sponsor credits. Do not add external promotions, tracking links or new affiliate links.
- Edit [tools/pages.py](tools/pages.py) for changes to generated Pages content. Regenerate rather than editing the generated category tables by hand.
- Keep published paths stable. When a move is necessary, update [the path map](workflows/paths.csv) as well as the catalog and any translated summaries.
- Keep GitHub Actions changes separate from template contributions. Do not add third-party Actions.

## Reporting a problem

For a broken workflow, include its path, your n8n version, the failing node and a redacted error message. Never post a working key or private payload. Suggest a new category with examples of workflows that do not fit the existing tasks.
