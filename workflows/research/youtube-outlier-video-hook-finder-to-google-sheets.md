# Weekly YouTube Outlier Video and Hook Finder to Google Sheets

Finds breakout long-form YouTube outlier videos for a list of niche keywords every Monday, compares marginal view velocity (`viewsPerDaySinceLastCheck`) against previous Monday rows in Google Sheets, and appends title hook patterns without requiring a YouTube Data API v3 key.

## Setup Notes

1. Import `youtube-outlier-video-hook-finder-to-google-sheets.json` into n8n (tested on n8n 1.76+).
2. Create a Google Sheet with a tab named `Outliers` and connect your Google Sheets OAuth2 credential in **Read Previous Outlier Rows** and **Save Outlier Hooks to Google Sheets**, replacing `YOUR_GOOGLE_SHEET_ID`.
3. Replace `YOUR_APIFY_API_TOKEN` in the **Apify: YouTube Outlier & Hook Finder** HTTP Request node with your Apify API token.

## External API & Data Disclosure

- **External service:** Calls the Apify Actor `dutran917~apify-youtube-outlier-analyzer` (`$5.00 / 1,000 videos` Pay-Per-Event; Apify accounts include `$5.00/month` in free platform usage).
- **Data sent outside n8n:** Only the public keyword strings in `queries` and formatting flags (`videoFormat`, `maxVideosPerQuery`, `onlyOutliers`) leave n8n to `api.apify.com`. Google Sheet contents stay inside n8n and Google Sheets.

## Sample Input & Expected Result

- **Sample Input (`jsonBody`):**
  ```json
  {
    "queries": ["n8n workflow tutorial"],
    "videoFormat": "longform",
    "maxVideosPerQuery": 10,
    "onlyOutliers": true
  }
  ```
- **Expected Result:** Filters videos clearing `>= 2.2x` the niche median daily view velocity (excluding 3-minute Shorts), calculates `viewsPerDaySinceLastCheck` and `tractionStatus` (`FIRST_SEEN`, `TOO_SOON`, `GAINING_TRACTION`, `STEADY`, or `FADING_SPIKE`) against prior `videoId` entries, and appends ranked rows with `reusableTemplate` and `hookTriggers` to the `Outliers` sheet.

## License

CC-BY-4.0 — Author: Du Tran (`@dutran917`).
