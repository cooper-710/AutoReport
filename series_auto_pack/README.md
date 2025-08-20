# Sequence — Auto Series Reports (Zero-Click PDFs)

This repo generates your hitter PDFs **automatically at the start of every series** and emails them to you.

## How it works
- A GitHub Action runs each morning (configurable).
- It checks MLB schedule via StatsAPI to see if today is **Game 1 of a new series** for any configured player’s team.
- For each match, it executes your notebook **`notebooks/5 Hitter Visuals .ipynb`** to render the exact visuals and compiles a PDF.
- Emails the PDFs via SMTP (Gmail app password supported).

## Quick setup (one-time)
1. **Put your notebook** into the repo: `notebooks/5 Hitter Visuals .ipynb` (exact name or adjust `NOTEBOOK_PATH` in `config/settings.json`).
2. **Edit players** in `config/players.json` (examples included).
3. **Create a sender email** (recommend a dedicated Gmail) and generate an **App Password** (Google Account → Security → App passwords).
4. **Add GitHub Secrets** (Repo → Settings → Secrets and variables → Actions → *New repository secret*):
   - `SMTP_SERVER` = `smtp.gmail.com`
   - `SMTP_PORT` = `587`
   - `SMTP_USER` = `<your_gmail>@gmail.com`
   - `SMTP_PASS` = `<your app password>`
   - Optional: `DEFAULT_TO_EMAIL` = your address (used if a player doesn’t specify `emails`).
5. Commit & push. The workflow `.github/workflows/series_reports.yml` is already enabled.

## Customizing schedule
In `.github/workflows/series_reports.yml`, change the `cron:` to your preferred UTC time.

## Local test (optional)
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m src.series_runner --today 2025-08-19
```
Use `--force` to render even if it's not a series start.

## Outputs
- PDFs in `out/{PLAYER}/{YYYYMMDD}/...pdf`
- The action emails them as attachments.