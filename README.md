# Tech Daily Digest Agent

A small AI agent that reads five technology RSS feeds and creates a daily
five-bullet content digest for a technology brand. Every bullet contains a
news summary, why it matters, a brand post idea, and a link to the original
source.

## What it reads

1. [TechCrunch](https://techcrunch.com/feed/) — startups and technology business
2. [The Verge](https://www.theverge.com/rss/index.xml) — consumer technology
3. [Ars Technica](https://feeds.arstechnica.com/arstechnica/index) — technology and science
4. [WIRED](https://www.wired.com/feed/rss) — technology, science and culture
5. [MIT Technology Review](https://www.technologyreview.com/feed/) — emerging technology

The feed URLs are stored in `feeds.json`, so they can be changed without
editing the Python program.

## Requirements

- Python 3.10 or newer
- An OpenAI API key with API access and billing configured
- Internet connection

## Run it locally (Windows / VS Code)

1. Download or clone this repository and open its folder in VS Code.
2. Open the VS Code terminal in the project folder.
3. Create a virtual environment:

   ```powershell
   py -3.12 -m venv .venv
   ```

4. Activate it:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt and run:

   ```bat
   .venv\Scripts\activate.bat
   ```

5. Install the libraries:

   ```bash
   python -m pip install -r requirements.txt
   ```

6. Copy `.env.example` and rename the copy to `.env`. Put your API key after
   `OPENAI_API_KEY=`. Do not add quotes. Keep this file private.

   ```env
   OPENAI_API_KEY=your_secret_key
   OPENAI_MODEL=gpt-5.6
   ```

   If your API account does not have access to the default model, change
   `OPENAI_MODEL` to a model available in your API account.

7. Run the agent:

   ```bash
   python main.py
   ```

8. Read the generated file in the `output` folder. It is named
   `digest-YYYY-MM-DD.md`.

## The agent loop, step by step

1. **Load configuration:** `main.py` loads the API key and model name from the
   local `.env` file. The key is not written into the source code.
2. **Read sources:** the program loads the five feed URLs from `feeds.json`.
3. **Fetch RSS entries:** `feedparser` requests each feed and parses its
   entries into article records.
4. **Filter and clean:** duplicate links are removed, article text is cleaned,
   and articles older than 48 hours are skipped when a publication date exists.
   The agent keeps up to eight recent articles from each feed.
5. **Prepare model input:** the collected article titles, source names, dates,
   summaries and original URLs are passed to the OpenAI model with instructions
   to select five distinct stories.
6. **Generate content:** the model writes exactly five numbered bullets. Each
   bullet has a news summary, relevance, a brand post idea, and a source link.
   The prompt instructs the model to use only the supplied articles and URLs.
7. **Save the result:** Python writes the generated Markdown digest into the
   `output` folder using the current local date.
8. **Display the result:** the digest is also printed in the terminal.

This is a tool-using workflow in which the Python program gives the AI model
fresh information from external RSS sources, then the model turns that
information into a content plan. RSS fetching is handled by Python; the model
does not browse the web independently.

## Run automatically every day with GitHub Actions

The included workflow `.github/workflows/daily-digest.yml` is scheduled for
09:00 India Standard Time (03:30 UTC). GitHub Actions uses UTC for cron
schedules. You can also start it manually from the **Actions** tab.

1. Create a GitHub repository and upload/push all project files.
2. In the repository, open **Settings → Secrets and variables → Actions**.
3. Add a repository secret named `OPENAI_API_KEY` and paste your API key there.
   Never put the key in a source file or commit it to GitHub.
4. Optionally add a repository variable named `OPENAI_MODEL` if you want to
   override the default model.
5. Open **Actions**, select **Daily Tech Digest**, and choose **Run workflow**
   to test it.
6. The workflow generates the Markdown file and commits it into `output/`.

GitHub Actions may start scheduled workflows a little later than the exact
minute. The repository must have Actions enabled and the workflow must be on
the default branch.

## Project structure

```text
tech-daily-digest-agent/
├── .github/
│   └── workflows/
│       └── daily-digest.yml
├── output/
├── .env.example
├── .gitignore
├── feeds.json
├── main.py
├── README.md
└── requirements.txt
```

## Troubleshooting

- **401 authentication error:** check that the API key is active, copied fully,
  and belongs to an API account with access. Replace a revoked or incorrect
  key. Never share the key in screenshots or chat.
- **Model not available:** set `OPENAI_MODEL` to a model enabled for your API
  account.
- **Fewer than five articles:** check your internet connection and RSS feed
  availability, then run the program again.
- **PowerShell activation issue:** use the Command Prompt activation command
  shown above, or run `.venv\Scripts\python.exe main.py` after installing
  dependencies into that environment.

## Safety and source handling

The digest is an AI-generated content draft, not a substitute for checking the
original reporting. Review every source link and verify claims before
publishing. The agent is instructed not to invent URLs or article details.
