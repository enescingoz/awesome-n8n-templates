# Reconcile physical inventory by SKU and location

A physical count can match the store total while stock sits at the wrong locations. The fictional example has 19 lamps in both snapshots. East is short by two and West has two extra. Both pairs appear in a review worksheet.

## Try it

1. Import the JSON into an n8n instance that permits JavaScript Code nodes. Leave the workflow inactive. It uses only built-in nodes and needs no credentials, paid APIs or extra modules.
2. Select **Execute workflow**. The two example inputs are already present.
3. Open **Count summary JSON** and download the binary field **data**. Open **Review worksheet CSV** and download its **data** field too.
4. Check the summary status before using the worksheet. A successful execution can still return a stopped comparison.

The example contains nine rows per input. The status is **review**. The CSV has ten data rows across two locations. Two pairs are short, one is over, four are uncounted and three appear only in the count. One of the four uncounted pairs has a blank quantity and three have no count row. Two explicit zeros appear in the count, including one that agrees with expected stock.

## Use your own counts

In **Enter both CSVs**, replace both text fields with complete UTF-8 exports. Use **Fixed** values and preserve line breaks. Match each of the six column settings to the exact header in its own file. Keep the two exports separate and use the same cutoff time, units and locations. Use a current on-hand balance for expected stock. Available-to-sell quantities may exclude reserved units.

**expectedCsv**

```csv
SKU,Location,Expected
LAMP-204,East,12
LAMP-204,West,7
```

**countedCsv**

```csv
SKU,Location,Counted
LAMP-204,East,10
LAMP-204,West,9
```

Each input accepts up to 1 MiB, 5,000 data records and 256 columns. Use comma, semicolon, tab or pipe separators. Quote fields containing a separator and double embedded quotes. Headers must be distinct. Do not include blank records. Use whole, nonnegative quantities of up to 18 digits.

Match SKU and location exactly, including case and leading zeros. Each identifier may contain up to 256 visible characters without surrounding spaces. A blank count remains uncounted. Enter zero only after verifying that the item is absent. A pair missing from both files cannot be detected.

## Interpret the downloads

| Status | Meaning |
| --- | --- |
| **review** | Investigate differences, missing counts, unknown pairs or similar identifiers. The workflow never merges similar identifiers. |
| **stopped** | Fix duplicate pairs or invalid records on either side. Quantity comparisons are withheld for both files. |
| **agrees** | All supplied pairs agree and no identifier hints were found. The CSV contains a header only. |

Malformed CSV, invalid mappings and identical text using identical mappings stop execution with an error. Fix the source and rerun. Use only downloads from the current successful execution.

The JSON summary separates short and over units by location. Unit totals are decimal strings to preserve large quantities. CSV record numbers count the header as record one. The CSV quotes all fields and prefixes SKU and location text with an apostrophe to reduce spreadsheet interpretation. Use a trusted spreadsheet importer and keep identifiers as text.

The workflow creates review files only. It makes no store changes or external requests. Your n8n instance processes the pasted inputs and may retain workflow versions, logs, executions and binary output. Use an approved private instance. Remove private data before sharing a copy.

Copyright (c) 2026 FeedLatch contributors. MIT license. See the accompanying `reconcile-stocktake-by-location.LICENSE`.
