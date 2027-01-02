# Email Triage Lite

Reads exported emails as CSV, classifies each message by category and priority with deterministic keyword rules, appends the results to Google Sheets, and sends one digest through Gmail. It never replies to customers.

## Requirements

- n8n (tested on 2.50.15). Only core n8n nodes are used. No community nodes, LLM calls, or paid APIs are required. Standard n8n, Google Sheets, and Gmail costs depend on your own accounts.
- Google Sheets OAuth2 and Gmail OAuth2 credentials.

## Setup

1. Create a Google Sheet with a tab named `Email_Triage_Lite_Log` and this header:

   `triage_date, message_id, received_at, from_email, from_domain, mailbox, subject, category, priority, matched_keywords, item_status, severity, review_required, classifier`

2. In n8n, import [email-triage-lite.json](email-triage-lite.json) via **Workflows → Import from File**. Leave the workflow inactive until setup is complete.
3. Attach Google Sheets OAuth2 to **Append Email Triage Lite Log (Sheets)** and Gmail OAuth2 to **Send Triage Lite Digest (Gmail)**.
4. In **Workflow Configuration**, replace `YOUR_EMAIL@example.com` and `YOUR_SPREADSHEET_ID`. Set `as_of_date`, `vip_domains`, and optionally `mailbox_filter` (`support`, `sales`, `billing`, or `info`).
5. Run **Manual Trigger (Test Run)** with the embedded fictional sample, or paste your own CSV into `inbox_emails_csv`.
6. If another workflow on the same n8n instance uses the webhook path `p41-email-triage`, rename the path in the webhook node.

The workflow also has an hourly schedule trigger and a POST webhook trigger. `category_rules_csv` documents the built-in keywords; the classifier uses the keywords inside the Code node.

## Sample input

```csv
message_id,received_at,from_email,from_name,mailbox,subject,body
MSG-001,2026-12-31 08:10,anna.keller@brightworks.example,Anna Keller,billing,Invoice INV-2231 charged twice,"Hi, we were charged twice for invoice INV-2231. Please refund the duplicate payment."
MSG-002,2026-12-30 09:00,tom@northgate.example,Tom Reed,support,URGENT: dashboard outage,"The dashboard is down and login shows an error. We cannot access reports."
```

Expected result:
- MSG-001: category `billing`, priority `normal`, status `TRIAGED`.
- MSG-002: category `technical_support`, priority `urgent`, status `URGENT_REVIEW`.
- Overall status: `TRIAGE_ACTION_REQUIRED`. Two rows are appended to the sheet and one digest is emailed to `recipient_email`.

The full fictional sample embedded in the export has 11 rows: 9 triaged emails and 2 data-issue rows (a duplicate message ID and an invalid date and sender). An empty inbox skips quietly, with no email and no sheet rows.

## Data leaving n8n

The workflow reads CSV text; it does not read a mailbox itself. It writes sender addresses and domains, timestamps, subjects, categories, priorities, and keywords to the configured Google Sheet. It emails the digest, which contains sender addresses, categories, and priorities, to the single configured `recipient_email` through Gmail. No other external service receives the data.

## Limits

Categories and priorities come from fixed whole-word keyword lists, so some messages can be misclassified. Review the results before consequential use. The workflow does not write reply drafts or check response-time aging.

## License and attribution

Creative Commons Attribution 4.0 International (CC BY 4.0). See [email-triage-lite.LICENSE](email-triage-lite.LICENSE).

LabFlow Studio — https://labflow.agentcasebook.net
