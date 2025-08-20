
from __future__ import annotations
import os, json, datetime as dt
from typing import List, Dict, Any
from jinja2 import Template

from .series_utils import is_series_start
from .nb_exec import render_player_pdf
from .emailer import send_email

def _load(path): return json.loads(open(path).read())

def main(today: str | None = None, force: bool=False):
    base = os.path.dirname(os.path.dirname(__file__))
    players = _load(os.path.join(base, "config", "players.json"))
    settings = _load(os.path.join(base, "config", "settings.json"))
    nb_path = os.path.join(base, settings["NOTEBOOK_PATH"])

    # Dates
    _today = dt.date.fromisoformat(today) if today else dt.date.today()
    if settings["START_MODE"] == "season_to_date":
        start_date = f"{_today.year}-03-27"
    else:
        start_date = settings["FIXED_START"]
    end_date = _today.isoformat()

    # Email config from env (GH Secrets)
    SMTP_SERVER = os.getenv("SMTP_SERVER", "")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER = os.getenv("SMTP_USER", "")
    SMTP_PASS = os.getenv("SMTP_PASS", "")
    DEFAULT_TO = os.getenv("DEFAULT_TO_EMAIL", "")

    subject_tpl = Template(settings["EMAIL_SUBJECT"])
    body_tpl = Template(settings["EMAIL_BODY"])

    out_paths: List[str] = []

    for p in players:
        team_id = int(p["team_id"])
        series_info = is_series_start(team_id, _today)
        if not force and not series_info:
            continue  # skip if not Game 1

        # Render
        out_dir = os.path.join(base, "out", p["name"].replace(" ","_"), _today.strftime("%Y%m%d"))
        os.makedirs(out_dir, exist_ok=True)
        pdf = render_player_pdf(nb_path, p["batter_id"], p["name"], start_date, end_date, out_dir, dpi=int(settings["DPI"]))
        out_paths.append(pdf)

        # Email
        to_emails = p.get("emails") or ([DEFAULT_TO] if DEFAULT_TO else [])
        if not to_emails:
            print(f"[WARN] No recipients configured for {p['name']}; skipping email.")
            continue

        subject = subject_tpl.render(player=p, opponent=(series_info or {}).get("opponent","TBD"), today=_today.isoformat())
        body = body_tpl.render(player=p, opponent=(series_info or {}).get("opponent","TBD"), today=_today.isoformat(), series_info=str(series_info))
        send_email(SMTP_SERVER, SMTP_PORT, SMTP_USER, SMTP_PASS, to_emails, subject, body, [pdf])

    return out_paths

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--today", help="YYYY-MM-DD (for testing)")
    ap.add_argument("--force", action="store_true", help="Force render even if not series start")
    args = ap.parse_args()
    paths = main(today=args.today, force=args.force)
    print(paths)
