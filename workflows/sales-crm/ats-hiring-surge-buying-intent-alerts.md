# ATS Hiring Surge & Buying-Intent Alerts (6 ATS Engines)

Weekly workflow that queries public Greenhouse, Ashby, Lever, SmartRecruiters, Workable, and Recruitee career boards for B2B buying-intent signals, filters accounts with a hiring surge or active AI/enterprise-sales expansion, and posts a formatted summary to a webhook destination.

## Setup

1. Configure an n8n **Header Auth** credential named `Apify Bearer Token (Header Auth)` with header name `Authorization` and value `Bearer <YOUR_APIFY_API_TOKEN>`.
2. Edit the `Configure Target ATS Boards` Set node to list the companies you monitor (comma-separated, e.g. `greenhouse:vercel,ashby:linear,lever:outreach,smartrecruiters:Wise,workable:huggingface,recruitee:bunq`).
3. Replace the placeholder webhook URL in `Send Alert to Slack or CRM Webhook` with your destination webhook.
4. Keep the workflow inactive until tested manually with sample boards.

## Paid Dependencies & Data Flow

- Calls the hosted Apify Standby endpoint `https://everlasting-card--ats-hiring-intent-mcp.apify.actor/api/signals` using your Apify API token (free Apify accounts include sample credits; pay-per-event usage applies at scale).
- Only the configured company board slugs leave n8n in the query string; no customer PII or credentials are sent to external webhooks.

## License

MIT License — Everlasting Data Labs.
