# Daily EU/UK public tenders to Google Sheet and email (Apify)

Author: Scraper Shop (disclosure: we publish the Apify Actor this workflow calls). License: MIT, same as the source examples at https://github.com/NoahManning03/apify-tenders-examples.

## What it does

Every day at 07:00 (Europe/London) the workflow calls the Public Tender Alerts & Awards Monitor Actor on Apify through the built-in HTTP Request node. The Actor reads the official EU TED, UK Contracts Finder and UK Find a Tender feeds and remembers what it has already returned for the `stateKey`, so each run gets only notices that are new or changed. Matching alerts are appended to a Google Sheet and sent as one Gmail digest. If nothing new matched, no rows are written and no email is sent.

## Requirements

- An Apify account and API token. The Actor is pay per event (charged per alert returned); check its pricing page before scheduling.
- A Google Sheets OAuth2 credential and a Gmail OAuth2 credential.
- No community nodes.

## Setup

1. Create a Header Auth credential named `Authorization` with the value `Bearer <your Apify token>` and attach it to "Run tender monitor (Apify API)".
2. Edit `watchlists` in that node: `keywords` (case-insensitive substring on title and description), optional `cpvPrefixes` (for example `["72"]` for IT services) and `countries` (ISO-3, for example `["DEU","GBR"]`).
3. Create a sheet tab named `Tenders` with this header row, and put the spreadsheet ID in "Append to Google Sheet":
   `source, source_id, change_type, watchlist, matched_terms, title, buyer_name, buyer_country, notice_type, published_at, deadline, value_amount, value_currency, cpv_codes, awarded_to, possible_duplicate_of, notice_url, licence, attribution`
4. Set the recipient in "Send Gmail digest".
5. Run once by hand. The first run seeds the monitor and returns the latest matches; later daily runs return only new or changed notices.

## Sample input (sent to the Actor)

```json
{
  "mode": "newTenders",
  "sources": ["ted", "contracts_finder", "find_a_tender"],
  "publishedSince": "1d",
  "maxItems": 500,
  "stateKey": "n8n-eu-uk-daily",
  "watchlists": [{ "name": "My keywords", "keywords": ["software", "cloud", "cyber security"], "cpvPrefixes": [], "countries": [] }]
}
```

## Expected result

One row per alert with the normalised fields above, including `notice_url`, `change_type` (`new`, `amended` or `awarded`) and the source `attribution`. Contact-person data from the source feeds is dropped by the Actor before output.

Data leaves n8n to Apify (the watchlist keywords and filters) and from Apify to Google Sheets and Gmail.
