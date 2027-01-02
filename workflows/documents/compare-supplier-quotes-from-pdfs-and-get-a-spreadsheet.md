# Compare supplier quotes from PDFs and get a spreadsheet with Saetta AI

Upload two or more quotes in a form and download one Excel file: a column per supplier, a row per item, then totals, delivery, payment terms and up to five questions to ask before you choose.

## Setup

1. Create an API key on your [Saetta AI account page](https://saettaai.com/account?tab=keys). It needs a paid plan, from US$15 a month.
2. In the node **Compare with Saetta AI**, create a Header Auth credential. Name: `Authorization`. Value: `Bearer YOUR_KEY`.
3. Click **Execute workflow** and open the form.

## What leaves n8n

The text of the PDFs and what you type into the form go to Saetta AI. The PDFs themselves stay in n8n.

## Sample input

What do you need: `12 office chairs with armrests and 4 oak desks, delivered to the second floor and assembled before the end of January`

`example-office-furniture.pdf` (made up):

```text
EXAMPLE OFFICE FURNITURE
Quote EF-2041    Date: 4 January 2027    Valid until: 31 January 2027

Item                                   Qty   Unit price   Amount
Office chair, adjustable arms           12       185.00   2,220.00
Desk 160 x 80 cm, oak                    4       340.00   1,360.00
Delivery to second floor                 1        95.00      95.00
Subtotal                                                  3,675.00
Sales tax 8 %                                               294.00
Total USD                                                 3,969.00

Delivery: three weeks after the order. Assembly is not included.
Payment: 50 % with the order, the rest within 14 days of delivery.
```

`sample-workspace-supply.pdf` (made up, with a wrong amount for the desks):

```text
SAMPLE WORKSPACE SUPPLY
Quotation no. 7718            5 January 2027

12 x Task chair with armrests        172.00 each      2,064.00
4 x Oak desk 160 x 80                355.00 each      1,390.00
Assembly of all pieces               1                  240.00
Subtotal                                              3,694.00
Sales tax 8 %                                           295.52
Total USD                                             3,989.52

Free delivery to the kerb. We deliver within 10 working days.
Payment within 30 days. This offer is valid until 20 January 2027.
```

## Expected result

`quote-comparison.xlsx` with these rows, among others:

| Point | Example Office Furniture | Sample Workspace Supply |
| --- | --- | --- |
| Office chair with armrests | 2220 | 2064 |
| Oak desk 160 x 80 cm | 1360 | 1390 |
| Assembly | not quoted | 240 |
| Total | 3969 | 3989.52 |
| Sums checked | all sums are right | Oak desk 160 x 80 cm: 4 x 355 is 1420, not 1390 |

The wording of items and questions changes a little from run to run. The sums are checked by a code step, not by the model.

## Limits

- It reads PDFs with text, not scans. A scan or a single file stops the workflow; its execution shows why.
- Check the amounts against the quotes before you order.
