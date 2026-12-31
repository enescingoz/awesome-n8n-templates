# Send new YouTube replies to Slack

Checks one public YouTube video every hour and sends one Slack digest when there are new replies to previously seen comment threads. Top-level comments are not sent to Slack. Uses only built-in n8n nodes.

## Preview

Import the JSON and leave the workflow inactive. Run **Manual preview**. The separate **Preview digest** branch uses five fictional rows: a parent comment, an older reply, two new replies and a duplicate. The result is one preview message containing two unique replies. This branch sends no requests.

## Setup

1. Save the imported workflow. In **Settings**, set `video` to one YouTube URL or video ID and `slackChannel` to the destination Slack channel ID.
2. Create an n8n **Header Auth** credential for Apify: header `Authorization`, value `Bearer YOUR_APIFY_TOKEN`. Select it on **Apify | Start**, **Apify | Poll** and **Apify | Fetch**.
3. Create a separate Header Auth credential with `Authorization` = `Bearer YOUR_SLACK_BOT_TOKEN`. Select it only on **Send one digest**. Give the Slack bot `chat:write` and invite it to the destination channel.
4. Set `liveMode` to true, save and activate the workflow. While `liveMode` is false, scheduled checks stop before calling Apify.

## Example input and result

For a saved workflow, the enabled settings pass one video URL to Apify. If the dataset contains these fictional rows:

```json
[
  {"commentId": "parent1", "isReply": false, "isNewReply": false, "text": "Does this work?"},
  {"commentId": "parent1.r1", "isReply": true, "isNewReply": true, "text": "The update fixed the missing captions."}
]
```

Slack receives one digest titled **1 new YouTube reply**, containing that reply text and a direct link to the reply. If the next check has no new replies, no Slack message is sent.

## Costs

The Actor is [`forge-data/youtube-comments-scraper`](https://apify.com/forge-data/youtube-comments-scraper) on Apify. It currently costs **$0.25 per 1,000 returned comments or replies** on the Free tier, with no start fee. From **January 13, 2027 at 17:55 UTC**, the price is **$0.50 per 1,000** on the Free tier ($0.40 on Gold and higher). Each check requests up to 40 rows and has a $0.01 charge cap. To keep up to 40 rows after the price change, change `maxTotalChargeUsd` in **Apify | Start** to `0.02`. Top-level comments returned by the Actor are also billed. A check with no unseen rows costs $0. n8n and Slack costs depend on your plans.

## Data and limitations

n8n sends the video URL to Apify with your Apify credential. Apify returns public comments and replies with anonymized authors. n8n sends only matching reply text and links to the Slack channel you choose. Public comments can still contain personal details, so choose the channel accordingly.

The first check for a new video records a baseline. The Actor revisits up to 50 tracked threads per video for up to 14 days, with up to 20 replies per parent. Busy threads or capped runs can leave gaps. n8n stores up to 500 recently delivered reply IDs after successful delivery. If delivery fails or times out, check Slack and the saved execution before retrying.

The workflow starts one Actor run per check and polls for its result. A failed run stops the workflow without starting another run.

## Attribution

Original workflow by Forge Data, under the accompanying MIT license. Forge Data makes the Apify Actor used by this workflow.
