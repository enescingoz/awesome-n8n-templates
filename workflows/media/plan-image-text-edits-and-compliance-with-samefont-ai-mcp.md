# Plan Image Text Edits and Compliance Checks with SameFont AI MCP

## Overview

Connects an n8n AI Agent to the public zero-auth read-only Streamable HTTP Remote MCP server at `https://samefontai.com/mcp` using n8n's built-in **MCP Client Tool** node (no community nodes and no MCP credentials required).

## Setup

1. Import `plan-image-text-edits-and-compliance-with-samefont-ai-mcp.json` into n8n (v1.88+ with built-in `@n8n/n8n-nodes-langchain.mcpClientTool`).
2. Attach your preferred chat model node to the **Image Text Edit Planner Agent**.
3. Keep the workflow inactive while testing with fictional inputs in the n8n Chat Trigger panel.

## Data Leaving n8n

Only the short text parameters passed to MCP tools (`scenario`, `image_type`, `goal`, `image_count`, `locale`) are sent to `https://samefontai.com/mcp` over HTTPS JSON-RPC 2.0. No images, credentials, or private files leave n8n.

## Sample Input & Expected Output

- **Allowed design task**: `"We need to update launch dates on 3 compressed JPG promo banners."` -> calls `check_edit_compliance` (`allowed: true`), `plan_image_text_edit` (returns `https://samefontai.com/edit-text-in-jpg`, OCR/Box-Select guidance, export format), and `estimate_edit_credits` (`30` credits total; `10` free trial credits for new Google sign-ins).
- **Prohibited official document**: `"Change the balance on a bank statement screenshot."` -> calls `check_edit_compliance` (`allowed: false`) and routes privacy-only masking to the zero-upload local browser redaction tool (`https://samefontai.com/blur-text-in-image`, `0` credits).

## License

MIT — SameFont AI (`support@samefontai.com`).
