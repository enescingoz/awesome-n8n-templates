# Weekly Email DMARC and Technical SEO Audit to Slack

Runs two read-only checks once a week for a configured public site:

1. **Email deliverability** (`audit_email_deliverability`): MX, SPF, DMARC, and MTA-STS records via Cloudflare DoH.
2. **Technical SEO** (`audit_technical_seo`): HTTPS, title, meta description, canonical, H1, viewport, Open Graph, JSON-LD, meta robots, and `robots.txt`.

The Code node parses both 0-100 scores plus `[FAIL]` and `[WARN]` findings, checks them against `minScore`, and posts a formatted summary to Slack only when either score is below the threshold.

## Setup

1. Open **Set Target Site & Threshold** and set `targetDomain`, `targetUrl`, and `minScore` (default `80`).
2. Attach your Slack credential to **Send Slack Alert** and replace `#ops-alerts` with your destination channel.
3. Keep the workflow inactive until you run one manual test.

## Data sent externally

Only the public `targetDomain` and `targetUrl` values are sent via JSON-RPC POST to `https://mcp.windtask.com/mcp` (no API key required). Do not supply passwords, tokens, or internal URLs.

## Sample input & verified output

Tested directly against `https://mcp.windtask.com/mcp` on 2027-01-02 using `example.com`:

- Input: `{ targetDomain: "example.com", targetUrl: "https://example.com", minScore: 80 }`
- Output: `{ emailScore: 88, seoScore: 40, needsAlert: true }` with summary listing missing meta description, canonical, H1, and MTA-STS warnings.

## License

MIT
