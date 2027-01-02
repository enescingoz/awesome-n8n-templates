# Review affiliate payout terms for PayPal eligibility

Import the inactive JSON and execute it as supplied. The five fictional inputs should produce two review items in **Prepare terms review**:

| Domain | Expected result |
| --- | --- |
| atlas.example | Keep the commission and terms URL for a manual country check. |
| birch.example | Exclude: PayPal flag is false. |
| cedar.example | Exclude: no program found. |
| delta.example | Exclude: the string `"false"` is not a JSON boolean. |
| elm.example | Keep for follow-up, with a blank URL and a prompt to find the terms. |

Replace the array under `programs` in **Paste program export**. Each object needs a nonblank `domain` and literal JSON `true` values for `hasAffiliateProgram` and `supportsPayPal` to pass. Supply `commissionHeadline` and an HTTPS `programPageUrl` when available. The workflow projects only the domain, commission, terms page and next check. It does not visit URLs, verify payouts or write to a CRM. Treat imported links as untrusted.

The workflow uses built-in nodes and requires no credentials. All processing stays inside your n8n instance. Its execution history may retain the input. Use an existing export or prepare the rows by hand.

## CLI check

Tested with n8n 2.21.3. The export omits the instance-specific workflow ID. For CLI import, save only this JSON in a new directory and use `n8n import:workflow --separate --input=./that-directory` so n8n assigns a fresh ID. The single-file CLI path on this version expects an ID.

## Origin and license

Adapted from the PayPal filter in [workflow 03](https://github.com/w408889188/apify-b2b-lead-workflows/blob/main/n8n/03-saas-affiliate-program-auditor.json). The original uses a paid Apify lookup. This version replaces that request with local input, checks both flags and adds the terms review step. A network default can differ from the merchant's agreement.

```text
MIT License

Copyright (c) 2026 Apify B2B Lead Workflows Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
