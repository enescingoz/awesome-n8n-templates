# Route B2B DMARC & MX Deliverability Leads with Apify ZafarIQ

Audits a batch of company domains using the ZafarIQ Apify Actor over standard n8n HTTP Request (compatible with both n8n Cloud and self-hosted instances), skips unreachable/dead domains, and splits live leads into two outreach-ready branches based on DMARC policy status.

## Requirements

- **n8n:** v1.x or v2.x (standard core nodes only; no community nodes or `$env` variables required).
- **Apify account & Personal API Token:** Configured as an **HTTP Header Auth** credential:
  - Name: `Authorization`
  - Value: `Bearer YOUR_APIFY_API_TOKEN`
- **Paid API note:** Calling the ZafarIQ Apify Actor uses Apify platform compute/pay-per-event usage after the free trial allowance (pre-filled demo domains + up to 25 custom domains on free accounts). Dead, parked, or HTTP 403 domains are skipped without charging the enrichment event.

## Data Leaving n8n

The domain strings from **Input Prospect Domains** are sent via HTTPS POST to `https://api.apify.com/v2/acts/muzammilhussain5~b2b-domain-lead-enricher/run-sync-get-dataset-items`. No passwords, API secrets, or private messages are sent.

## Sample Input

```json
["ahrefs.com", "linear.app", "posthog.com", "apify.com"]
```

## Expected Output

- **True branch (`Format Weak DMARC Pitch`):** Live domains whose `dmarcStatus` is `Missing` or `Monitor Only (none)`, formatted with `segment`, `domain`, `primaryEmail`, `emailProvider`, `dmarcStatus`, `leadScore`, and a deliverability-focused `coldEmailHook`.
- **False branch (`Format Standard Outreach Row`):** Live domains with enforced DMARC (`quarantine` or `reject`), formatted with `techStackSummary`, `adPixelsSummary`, and the actor's signal-based `coldEmailHook`.
- Domains where `status !== "success"` are filtered out before routing.

## Test Notes

- Verified JSON structure, node versions (`manualTrigger` v1, `set` v3.4, `httpRequest` v4.2, `if` v2), and live actor output fields (`status`, `domain`, `primaryEmail`, `emailProvider`, `dmarcStatus`, `leadScore`, `techStackSummary`, `adPixelsSummary`, `coldEmailHook`).
- Workflow is kept `active: false` with placeholder credentials.
