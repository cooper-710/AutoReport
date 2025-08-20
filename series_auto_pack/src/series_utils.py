
from __future__ import annotations
import datetime as dt
import requests
from typing import Dict, Any, Optional

MLB_SCHEDULE = "https://statsapi.mlb.com/api/v1/schedule"

def is_series_start(team_id: int, date: dt.date) -> Optional[dict]:
    """
    Returns schedule item if today is game 1 of a new series for team_id, else None.
    Uses StatsAPI: if seriesGameNumber == 1 for any game today.
    """
    params = {
        "sportId": 1,
        "teamId": team_id,
        "date": date.strftime("%Y-%m-%d"),
    }
    r = requests.get(MLB_SCHEDULE, params=params, timeout=20)
    r.raise_for_status()
    data = r.json()
    dates = data.get("dates", [])
    if not dates:
        return None
    games = dates[0].get("games", [])
    for g in games:
        if g.get("seriesGameNumber") == 1:
            # Return opponent name for email convenience
            away = g.get("teams", {}).get("away", {}).get("team", {}).get("name")
            home = g.get("teams", {}).get("home", {}).get("team", {}).get("name")
            opp = away if g.get("teams", {}).get("away", {}).get("team", {}).get("id") != team_id else home
            return {"game": g, "opponent": opp}
    return None
