# Fill PDF forms in bulk from Google Sheets rows, then email and archive each copy

Use this workflow when a spreadsheet row should produce its own completed copy of a fixed, fillable PDF. It inspects field names once per batch, rejects unknown columns before filling, and records the outcome for each row.

## Set up a fictional test

1. Import the JSON and leave the workflow inactive. Install the verified `n8n-nodes-pdfops` community node. Select a PDFops API credential on **Inspect PDF Fields** and **Fill Form for Row**. Each document fill uses your PDFops allowance.
2. Use a separate worksheet and Drive folder. Connect Google Sheets and Drive, choose the destination folder in **Save Filled PDF to Drive**, and connect Slack to a private test channel. Connect a dedicated Gmail test credential and route delivery to an approved test sink. If you do not have a dedicated sink, use **Execute step** on **Save Filled PDF to Drive** for the initial check, then leave the workflow inactive.
3. In **Set Batch Config**, enter the worksheet URL, sheet name and Slack channel. Keep the sample form URL and `flatten` enabled. Set `maxRowsPerRun` to `1`. Add the header and sample row below, and use your dedicated test recipient if exercising Gmail.

```csv
customer_name,total,email,status,pdf_link
Cedar Test Company,125.00,test-recipient@example.invalid,,
```

Run once in the editor with a dedicated sink, or stop at the Drive step. The sample form should show **Cedar Test Company** and **125.00** in a one-page PDF called `Cedar-Test-Company.pdf`. Reopen the Drive copy to check both values. A completed delivery writes `done` to that row and retains the Drive link. Replace the reserved `example.invalid` address before connecting test delivery. Test with one fictional row before enabling the hourly schedule.

## Use your own form

Set the blank PDF URL in **Set Batch Config**. It must be reachable by n8n. Match the worksheet headers to the template’s exact PDF field names. Keep the `status`, `pdf_link` and configured recipient columns. Place template copies only where their contents can be shared with the services you configure. The blank PDF and mapped row values go to PDFops for filling, the completed file goes to Google Drive and Gmail, and Slack receives run counts or a batch error message.

Only rows with a blank `status` enter a run. Wait for each run to finish before starting another. If delivery times out after the row becomes `sending`, check Gmail Sent before clearing the status so a retry does not send a second copy. A row with a validation error retains the error message. Rows blocked by a temporary fill or Drive error stay eligible for a later run.

See the accompanying MIT license.
