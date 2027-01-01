# Website AI-SEO and llms.txt Readiness Audit to Google Sheets

Audits a batch of target domain URLs for AI search readiness (`/llms.txt` on root and `docs.*` subdomains, 16 AI crawler directives in `robots.txt`, JSON-LD schema, and heading structure), filters domains missing `/llms.txt`, and appends their readiness scores, public contact emails, and generated `/llms.txt` files to Google Sheets.

## Setup Notes

1. Import `ai-seo-llmstxt-readiness-audit-to-google-sheets.json` into n8n (tested on n8n 1.76+).
2. Create a Google Sheet with a tab named `GEO_Leads` and connect your Google Sheets OAuth2 credential in **Export Score + Contact Emails + Ready llms.txt**, replacing `YOUR_GOOGLE_SHEET_ID`.
3. Replace `YOUR_APIFY_API_TOKEN` in **Apify: AI-SEO & llms.txt Bulk Auditor** with your Apify API token, and edit the `urls` array with the domains you want to audit.

## External API & Data Disclosure

- **External service:** Calls the Apify Actor `dutran917~apify-geo-llmstxt-auditor` (`$4.00 / 1,000 audited pages` Pay-Per-Event; Apify accounts include `$5.00/month` in free platform usage).
- **Data sent outside n8n:** Only the target public website URLs in `urls` and crawl limits (`maxPagesPerDomain`, `concurrency`) are sent to `api.apify.com`.

## Sample Input & Expected Result

- **Sample Input (`jsonBody`):**
  ```json
  {
    "urls": ["https://linear.app", "https://cal.com"],
    "maxPagesPerDomain": 4,
    "generateLlmsFull": false,
    "concurrency": 5
  }
  ```
- **Expected Result:** Returns a `0-100` `geoScore`, `root_llms_txt` and `docs_subdomain_llms_txt` verification objects, `blockedAiBots`, and `generatedLlmsTxt` per domain, filters domains where `hasExistingLlmsTxt` is `false`, and appends them to the `GEO_Leads` Google Sheet tab.

## License

CC-BY-4.0 — Author: Du Tran (`@dutran917`).
