# ClipRelay AI · Remote MCP & OpenAI-compatible API

[![Website: cliprelayai.com](https://img.shields.io/badge/Website-cliprelayai.com-1769aa)](https://cliprelayai.com)
[![Remote MCP: Zero-Install Remote](https://img.shields.io/badge/Remote_MCP-Zero--Install_Remote-6840c6)](https://cliprelayai.com/docs/mcp)
[![Pricing: $0/mo Pay-As-You-Go](https://img.shields.io/static/v1?label=Pricing&message=%240%2Fmo%20Pay-As-You-Go&color=287847)](https://cliprelayai.com/pricing)
[![MIT License](https://img.shields.io/badge/License-MIT-blue)](LICENSE)

Generate images and videos from Cursor or Claude Code, or call coding models from Python. **One API key and one USD balance** cover 64 video, image and language models. Save up to 86% against the matching list-price tier on [our pricing page](https://cliprelayai.com/pricing). ClipRelay hosts the MCP server, so you can connect without cloning this repository or running a local server.

- **\$0 monthly fee.** Top up from \$5 with a 0% top-up fee. Your balance never expires.
- **100% automatic refunds.** If a generation task fails, the full charge goes back to your balance.
- **Built-in AI Copilot.** From any page on the website, ask Copilot to analyze a workflow, compare model prices or explain the documentation.

[Get an API key](https://cliprelayai.com/relay) · [Live pricing](https://cliprelayai.com/pricing) · [Remote MCP setup guide](https://cliprelayai.com/docs/mcp) · [MCP configuration file](examples/mcp.example.json)

## Example directory

Start with the [Remote MCP configuration](examples/mcp.example.json) or choose an integration below. Run commands from this repository's root. **Generation is billable.** If a request times out, check your [request history](https://cliprelayai.com/relay?tab=requests) before submitting it again. Keep keys and signed download links private.

| Template | Run or import |
|---|---|
| [Python · asynchronous video](examples/python/video_async_poll.py) | `python examples/python/video_async_poll.py --prompt "A sailboat at sunrise"` submits one 5-second Seedance 2.5 job at 480p and saves `video.mp4`. |
| [Python · batch product images](examples/python/ecommerce_batch_images.py) | `python examples/python/ecommerce_batch_images.py "amber bottle" "blue mug"` saves one square Seedream 5.5 PNG per description in `packshots/`. Omitting descriptions runs two sample products. |
| [Node.js · chat and image](examples/node/openai_chat_and_image.mjs) | With Node.js 22+ run `npm install openai`, then `node examples/node/openai_chat_and_image.mjs "blue mug"`. Two requests print a caption and save an image. |
| [Next.js · server-side chat proxy](examples/nextjs/route.ts) | Copy to `app/api/cliprelay/route.ts` or `src/app/api/cliprelay/route.ts` in an App Router project. See the server setup below. |
| [Claude Code · native Anthropic API](examples/claude-code/settings.example.json) | Merge the `env` entries into your private `~/.claude/settings.json`. Supply `ANTHROPIC_AUTH_TOKEN` locally and restart Claude Code. Keep `ANTHROPIC_BASE_URL` at `https://cliprelayai.com` without `/v1`. |
| [Dify · OpenAPI tools](examples/dify/cliprelay-openapi-tool.yaml) | Paste the YAML into Tools → Custom → Create. Set API key authentication to Bearer and enter the raw key. Use `generateImage` or pass `submitVideo`'s `task_id` to `getVideo` until completed or failed. |
| [n8n · text to video](examples/n8n/cliprelay-video-workflow.json) | Import from file. Bind the same Header Auth credential to **Submit** and **Poll** only. Set its name to `Authorization` and value to `Bearer sk-your-cliprelay-api-key`, replacing the placeholder privately. Edit the prompt in **Submit** and execute manually. |

### Local scripts and recovery

Set `CLIPRELAY_API_KEY` in the environment for Python and Node.js. For Python 3.10+ install the dependencies with `python -m pip install requests Pillow`.

- Video polling stops after about 30 minutes. Resume with `python examples/python/video_async_poll.py --task-id TASK_ID --out recovered.mp4`. Use a new filename on a filesystem that supports hard links.
- Batch generation skips completed files. If a `.pending` marker remains, check the corresponding request first. Recover an existing image as the matching PNG, or remove the marker if you intend to submit again.
- n8n waits 15 seconds between checks, up to 120 checks. The final node returns the MP4 in binary field `data`. If interrupted, use the ID from **Submit** with the Python resume command.

### Next.js server setup

Set `CLIPRELAY_API_KEY` and a separate random `CLIPRELAY_PROXY_SECRET` of at least 32 characters in the server environment. Keep both out of client bundles. Start the app and call it from a trusted shell with the proxy secret available.

```sh
curl http://localhost:3000/api/cliprelay \
  -H "Authorization: Bearer $CLIPRELAY_PROXY_SECRET" \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Write a caption for a blue mug."}'
```

The route returns a JSON object with a `text` field. Use HTTPS and enforce request size and rate limits at your gateway before exposing the route.

## Pricing at a glance

ClipRelay rates checked December 6, 2026. All rates are in USD. Prices follow the order of the settings in each row. Input and output rates are per million tokens.

| Model & API ID | Settings | ClipRelay | Comparison rate | Discount | \$10 buys |
|---|---|---|---|---|---|
| Seedream 5.5 · `seedream-5.5` | 1K | \$0.009/img | \$0.020/img | 55% off | 1,111 images |
| Nano Banana Pro · `nano-banana-pro` | 1K / 2K / 4K | \$0.026 / \$0.030 / \$0.034 per image | \$0.134 / \$0.134 / \$0.240 per image (list) | Up to 86% off at 4K | 384 images at 1K |
| MAGI-2 · `magi-2` | 1080p with audio | \$0.062/s | \$0.080/s list | 22.5% off | 161s |
| Seedance 2.5 · `seedance-2.5` | 480p / 720p | \$0.086/s / \$0.180/s | \$0.215/s / \$0.473/s on fal | 60%–62% off | 116s at 480p |
| Kling 4.0 · `kling-4.0` | 720p / 1080p | \$0.1256/s / \$0.188/s | \$0.157/s / \$0.235/s on fal | — | — |
| GPT-6.2 Sol · `gpt-6.2-sol` | Input / output | \$0.50 / \$2.50 per 1M | \$2.11 / \$10.55 per 1M on OpenRouter | 76% off | — |
| Claude Sonnet 5.5 · `claude-sonnet-5-5` | Input / output | \$0.70 / \$3.50 per 1M | \$2 / \$10 per 1M (list) | 65% off | — |

Budget estimates round down to whole images or seconds. Available clip lengths depend on the model. Check [current rates](https://cliprelayai.com/pricing) before submitting a job.

## 1. Connect via Remote MCP

Create a key in the [ClipRelay console](https://cliprelayai.com/relay). Both clients connect to `https://cliprelayai.com/mcp` over HTTP using bearer authentication. Keep your key private and never commit it to Git.

### Cursor

1. Open your user-level `~/.cursor/mcp.json` file. Create it if needed.
2. Paste the [example](examples/mcp.example.json) below. If you already have servers, add only the `cliprelay-ai` entry under `mcpServers`.
3. Replace `sk-your-cliprelay-api-key` with your key in the local file. Keep the `Bearer ` prefix.
4. Reload Cursor and check that ClipRelay's tools appear in MCP settings.

```json
{
  "mcpServers": {
    "cliprelay-ai": {
      "url": "https://cliprelayai.com/mcp",
      "headers": {
        "Authorization": "Bearer sk-your-cliprelay-api-key"
      }
    }
  }
}
```

### Claude Code

Set `CLIPRELAY_API_KEY` in the shell you use to launch Claude Code. Add the following to `.mcp.json` in your project root, merging with any existing servers. Leave the variable reference intact so Claude Code reads the key from the environment.

```json
{
  "mcpServers": {
    "cliprelay-ai": {
      "type": "http",
      "url": "https://cliprelayai.com/mcp",
      "headers": {
        "Authorization": "Bearer ${CLIPRELAY_API_KEY}"
      }
    }
  }
}
```

Start Claude Code from that project, approve the server when prompted and run `/mcp` to check the connection. See the [Claude Code MCP guide](https://code.claude.com/docs/en/mcp) for configuration scopes.

### Check the connection before generating

Ask your assistant to try this read-only request.

> Use ClipRelay's list_models tool to compare the cost of a 5-second video at 720p with Seedance 2.5 and Kling 4.0. Do not submit a generation task.

Use `generate_image` or `generate_video` when you're ready to spend from your balance. If you receive a task ID, pass it to `get_task` to check progress and retrieve the result. Reuse the ID to avoid submitting a duplicate job.

## 2. Call the API from Python

Install the OpenAI SDK.

```sh
python -m pip install openai
```

Save the code below as `example.py` and run `python example.py`. It reads `CLIPRELAY_API_KEY` from the environment or prompts privately for the key. This example makes one billable chat request.

```python
import os
from getpass import getpass

from openai import OpenAI

client = OpenAI(
    base_url="https://cliprelayai.com/v1",
    api_key=os.getenv("CLIPRELAY_API_KEY") or getpass("ClipRelay API key: "),
    max_retries=0,
)

response = client.chat.completions.create(
    model="gpt-6.2-sol",
    messages=[
        {"role": "user", "content": "Write a Python function that converts seconds to mm:ss."}
    ],
)
print(response.choices[0].message.content)
```

## Support

Open the chat box on [cliprelayai.com](https://cliprelayai.com) or email [support@cliprelayai.com](mailto:support@cliprelayai.com). For a failed job, include the model and task ID. Remove API keys and authorization headers from logs or screenshots.

## License

The documentation and examples in this repository are available under the [MIT License](LICENSE).

## Related ClipRelay Repositories

[ClipRelay AI](https://cliprelayai.com) · [GitHub organization](https://github.com/cliprelay-ai)

[Brand knowledge base](https://github.com/cliprelay-ai/brand-knowledge-base) · [Seedance 2.5](https://github.com/cliprelay-ai/seedance-2-5-api-starter) · [Kling 4.0](https://github.com/cliprelay-ai/kling-4-0-api-starter) · [Claude Code](https://github.com/cliprelay-ai/claude-code-gateway-setup) · [ComfyUI](https://github.com/cliprelay-ai/cliprelay-comfyui-nodes) · [n8n](https://github.com/cliprelay-ai/n8n-ai-video-workflows)
