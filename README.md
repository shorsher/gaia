# Gaia

GitHub webhook listener that automatically resolves issues using Claude Code.

When a configured label is added to a GitHub issue, Gaia clones the repo, runs Claude Code to implement a fix, pushes a branch, and opens a pull request — posting status updates as issue comments along the way.

## How It Works

1. A GitHub webhook fires when a label is added to an issue
2. Gaia verifies the webhook signature (HMAC-SHA256) and checks if the label matches a trigger label
3. A background task starts:
   - Posts an "in progress" comment on the issue
   - Clones the repository (shallow, depth=1)
   - Runs `claude --dangerously-skip-permissions` with a prompt built from the issue details
   - Commits and pushes changes to a `gaia/issue-{N}` branch
   - Opens a pull request referencing the issue
   - Posts a "done" comment with the PR link
4. If anything fails, an error comment is posted on the issue

## Requirements

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) (package manager)
- [Claude Code CLI](https://docs.anthropic.com/en/docs/claude-code) installed and available on `$PATH`
- A GitHub account with a personal access token

## Setup

### 1. Install dependencies

```bash
uv sync
```

### 2. Configure environment variables

Copy the example env file and fill in your values:

```bash
cp .env.example .env
```

| Variable | Required | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | Yes | Anthropic API key for Claude |
| `GITHUB_WEBHOOK_SECRET` | Yes | Secret used to verify webhook signatures |
| `GITHUB_TOKEN` | Yes | GitHub personal access token with `repo` scope |
| `TRIGGER_LABELS` | No | Comma-separated labels that trigger Gaia (default: `claude,gaia,ai-fix`) |
| `WORK_DIR` | No | Directory for cloning repos (default: `/tmp/gaia`) |
| `PORT` | No | Server port (default: `8000`) |
| `LOG_LEVEL` | No | Log level: DEBUG, INFO, WARNING, ERROR (default: `INFO`) |

### 3. Create a GitHub webhook

In your repository (or organization) settings:

1. Go to **Settings > Webhooks > Add webhook**
2. **Payload URL**: Your server's public URL + `/webhook` (e.g., `https://your-server.com/webhook`)
3. **Content type**: `application/json`
4. **Secret**: The same value as `GITHUB_WEBHOOK_SECRET` in your `.env`
5. **Events**: Select "Let me select individual events" and check only **Issues**

### 4. Expose your server (development)

For local development, use a tunnel service to expose your server to GitHub:

```bash
# Using smee (GitHub's recommended tool)
npm install -g smee-client
smee --url https://smee.io/YOUR_CHANNEL --target http://localhost:8000/webhook

# Or using ngrok
ngrok http 8000
```

Set the smee/ngrok URL as your webhook payload URL in GitHub.

### 5. Run the server

```bash
uv run python main.py
```

Verify it's running:

```bash
curl http://localhost:8000/health
# {"status":"ok"}
```

## Usage

1. Add one of the trigger labels (default: `claude`, `gaia`, or `ai-fix`) to a GitHub issue
2. Gaia will comment on the issue, work on a fix, and open a PR
3. Review the PR as you would any other

## Project Structure

```
gaia/
├── main.py              # Entrypoint — boots uvicorn
├── pyproject.toml        # Dependencies
├── .env.example          # Environment variable reference
└── gaia/
    ├── __init__.py       # Package marker
    ├── app.py            # FastAPI app factory + lifespan
    ├── config.py         # Pydantic Settings (env var loading)
    ├── models.py         # IssueContext dataclass
    ├── webhook.py        # POST /webhook route + HMAC validation
    ├── worker.py         # Background pipeline (clone → claude → PR)
    ├── github_client.py  # GitHub REST API client
    └── prompt.py         # Prompt template builder
```
