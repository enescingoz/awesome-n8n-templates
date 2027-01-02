# Product Photo to Vertical Short Video with Multilingual Voiceover (Idea Grasp MCP)

Converts a public product photo URL and a 5-20 second narration script (any language) into a finished 9:16 vertical product video with synced multilingual voiceover and optional burned-in subtitles via a single reusable HTTP Request node (`Call Idea Grasp MCP`).

## Prerequisites & Data Disclosure
- **Core n8n nodes only** (Form Trigger, Code, HTTP Request, Switch, Wait). No community nodes required.
- **Paid API dependency**: Requires an Idea Grasp Bearer API key (`igk_...`, pay-as-you-go; headless server calls require any credit top-up from $5 USD). Configure one n8n **Bearer Auth** credential on `Call Idea Grasp MCP` and paste the `igk_...` token directly into **Token**.
- **Data leaving n8n**: The product photo URL, narration script, camera motion prompt, and selected model/voice options are sent over HTTPS JSON-RPC to `https://app.ideagrasp.io/mcp`.

## Sample Input
- Product Name: `Minimalist Mechanical Watch`
- Product Photo URL: `https://ideagrasp.io/demos/watch-cafe-vertical-poster.jpg`
- Voiceover Script: `Crafted for timeless precision. Built to stand out every single day.`
- Reframe Photo to 9:16 Studio Scene: `No — animate product photo directly`
- Video Quality: `480p Draft ($0.08/s · Kling 4.5)`
- Voice Style: `Sarah — Warm Multilingual Female`
- Add Burned Subtitles: `Yes — Clean captions (+$0.10)`

## Expected Output
`Format Seller Deliverable` returns JSON containing `final_video_url`, intermediate asset URLs (`keyframe_url`, `voiceover_url`, `raw_video_url`, `merged_video_url`), measured durations (`voiceover_duration_sec`, `video_duration_sec`), and per-stage credit and USD cost breakdown.

## License & Attribution
MIT License — authored by Idea Grasp (tested on local Docker `n8nio/n8n:latest` end-to-end across all stages).
