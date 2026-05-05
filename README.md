# TRUSTT Content Engine

Agentic content generation for TRUSTT (banking technology) targeting bank CXOs and CFOs.

A user gives a topic → the agent researches the web (news, Reddit, blogs) → writes a branded long-form article, cold email, and LinkedIn post.

## Project Layout

```
articles_generator/
├── marketingskills/           # 40 marketing skills (read-only reference)
├── trustt_content_engine/     # Python backend (orchestrator + FastAPI)
└── trustt_content_ui/         # Next.js frontend
```

## Quick Start

### 0. Clone the marketing skills dependency

The engine reads writing guidance from a third-party (MIT-licensed) repo at runtime. Clone it as a sibling to this folder:

```bash
# Inside the parent directory of this repo
git clone https://github.com/coreyhaines31/marketingskills.git
```

Final layout should be:
```
articles_generator/
├── marketingskills/        # cloned from coreyhaines31/marketingskills
├── trustt_content_engine/
└── trustt_content_ui/
```

If you place it elsewhere, update `paths.marketingskills_dir` in `trustt_content_engine/config.yaml`.

### 1. Backend — Python orchestrator + FastAPI server

```bash
cd trustt_content_engine

# Install dependencies
pip install -r requirements.txt

# Configure API keys
cp .env.example .env
# Edit .env and set:
#   ANTHROPIC_API_KEY=sk-ant-...   (for Claude)
#   OPENAI_API_KEY=sk-...          (for GPT)
#   TAVILY_API_KEY=tvly-...        (free at app.tavily.com)
# At minimum, you need Tavily + one of Anthropic/OpenAI.

# Fill in TRUSTT company details
$EDITOR context/trustt_company_context.md

# Option A — run as CLI
python main.py --topic "AI compliance automation for banks" --audience CFO
python main.py --topic "..." --audience CXO --provider openai --model gpt-4o

# Option B — run as API server (used by the UI)
uvicorn server:app --port 8000 --reload
```

### 2. Frontend — Next.js UI

```bash
cd trustt_content_ui

# Install
npm install

# Configure (optional — defaults to http://localhost:8000)
cp .env.local.example .env.local

# Run
npm run dev
# → http://localhost:3000
```

You need both servers running:
- Terminal 1: `uvicorn server:app --port 8000` (in `trustt_content_engine/`)
- Terminal 2: `npm run dev` (in `trustt_content_ui/`)

## What You Get Per Run

Outputs land in `trustt_content_engine/output/YYYY-MM-DD_topic-slug/`:

| File | Content |
|---|---|
| `research_brief.md` | Web/news/Reddit findings with sources |
| `content_plan.md` | Angles, thesis, hooks per channel |
| `article.md` | 1,500-2,500 word TRUSTT-branded article |
| `cold_email.md` | Subject + body + personalization notes |
| `linkedin_post.md` | 300-500 word thought leadership post |

## Provider Support

| Provider | Default Model | Notes |
|---|---|---|
| Anthropic | `claude-sonnet-4-6` | Uses prompt caching (~75% cheaper for repeat runs) |
| OpenAI | `gpt-4o` | Auto-caching by OpenAI; same tool-calling agent loop |

Switch providers via UI dropdown, CLI `--provider`, or `config.yaml`.

## Architecture

```
Browser → Next.js (3000) → FastAPI (8000) → Orchestrator → LLM Provider → Tavily
                    ↑ SSE stream
                  progress
```

Five sequential phases per run:
1. **Research** — agentic tool-use loop (search_web, search_news, search_reddit)
2. **Plan** — synthesizes research into a content plan
3. **Article** — long-form using `copywriting` + `ai-seo` skills
4. **Cold Email** — using `cold-email` skill
5. **LinkedIn** — using `social-content` skill

The 40 marketing skills in `marketingskills/skills/` are loaded at runtime and injected into prompts as writing guidance.
