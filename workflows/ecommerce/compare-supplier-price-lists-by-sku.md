# Compare supplier price lists by SKU in n8n

Find price cuts before placing an order. This workflow compares two supplier exports, ranks price changes by percentage and separates new products from missing ones. It ends with a single report you can review in n8n. It never places orders or edits your catalog.

**[Download the workflow](compare-supplier-price-lists-by-sku.json)**

## Run the example

1. Save [the workflow JSON](compare-supplier-price-lists-by-sku.json) and import it into n8n using **Import from File**.
2. Create one **Header Auth** credential. Enter `Authorization` for **Name**. For **Value**, type `Bearer`, a space and your [Apify API token](https://console.apify.com/settings/integrations). The token needs permission to run this Actor and read the run's key-value store.
3. Select the same credential in **Compare price lists** and **Fetch changed rows**. Keep the token in n8n credentials, outside the workflow JSON.
4. Click **Execute workflow** and open **Supplier price report**. Only the manual trigger starts a run.

The example submits two synthetic lists to the Apify Actor `mndgns/dataset-diff-price-changes`. Each execution starts one billable comparison. At $0.40 per 1,000 returned rows, the three example changes cost **$0.0012**. The workflow sets a **$0.02** event budget and a limit of 50 rows per run. The second request reads the saved report from the same run. There is no automatic retry.

| SKU | Previous | Current | What to look for |
| --- | ---: | ---: | --- |
| A42 | 25 | 20 | First entry in `priceDrops`, down 5 or 20% |
| B18 | 14 | 14.01 | Ignored because the move is below 0.05 |
| C27 | 50 | — | Listed in `missingProducts` |
| D35 | — | 18 | Listed in `newProducts` |

## Use your own exports

Open **Supplier snapshots** and edit the JSON. Keep one product per `sku` and a numeric `price` in the same currency and units in both lists. Use strings for SKUs with leading zeros. The comparison stops on duplicate SKUs. Extra columns can produce their own changes. Use `ignoreFields` for timestamps or other columns you want to skip.

For example, replace the entire input with this pair of snapshots to check an increase and a drop.

```json
{
  "previousRows": [{"sku":"001","price":40},{"sku":"002","price":10}],
  "currentRows": [{"sku":"001","price":34},{"sku":"002","price":11}],
  "keyFields": ["sku"],
  "numericFields": ["price"],
  "minAbsoluteDelta": 0.05,
  "duplicates": "error",
  "includeUnchanged": false,
  "offset": 0,
  "maxResults": 50
}
```

For hosted CSV or JSON, remove the two inline arrays and supply `previousUrl`, `currentUrl`, `previousExpectedRows` and `currentExpectedRows`. Use direct public HTTPS links and counts excluding header rows. For two finished, public Apify datasets, replace the inline arrays with `previousDatasetId` and `currentDatasetId`. Never put access tokens in URLs.

## Read the report

- `report` contains a short text summary and up to three price drops. The arrays contain all changes on the current page.
- `priceDrops` and `priceIncreases` contain the old price, new price, signed `absolute` movement and signed `percent`. For a previous price of zero, `percent` is `null`.
- `newProducts`, `missingProducts` and `otherChanges` cover the remaining changes. A missing SKU could mean an incomplete export. Verify coverage before acting.
- `totals` covers the full comparison. `page` describes the rows actually delivered. Use `complete` to guard any downstream automation.

For a partial report, keep both snapshots fixed and set `offset` to the number in `page.nextOffset`. Run again and combine the page arrays. Each additional page starts a separate billable comparison. Count the overall totals only once. If the next offset is null and the budget prevented delivery, check the run in Apify before retrying.

To send a later notification only for a complete report with a price drop of at least 10%, add an **If** node after the report. Use this Boolean expression with **is true**.

```js
{{ $json.complete && $json.priceDrops.some(item => item.percent !== null && item.percent <= -10) }}
```

## Data handling

Both HTTP requests use the fixed host `api.apify.com`. The workflow validates the storage location returned by Apify and drops the signed URL before building the second request. Apify stores the input and output for the run. Intermediate n8n nodes can show product data and temporary file links. Keep execution details private and use only files you have permission to share with Apify. Replace any real data with synthetic rows before exporting your workflow.

The template author maintains the paid Apify Actor used in this example and earns a share of paid usage.
