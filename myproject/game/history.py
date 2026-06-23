import json
import os
from datetime import datetime
from threading import RLock

HISTORY_FILE = os.path.join(os.path.dirname(__file__), "game_history.json")
_HISTORY_LOCK = RLock()


def get_box(boxes, box_id):
    for b in boxes:
        if b["id"] == box_id:
            return b
    return None


def save_game_history(game):
    with _HISTORY_LOCK:
        history = _load_all()
        selected_box = get_box(game["boxes"], game["selected_box_id"]) if game["selected_box_id"] else None
        entry = {
            "id": game["id"],
            "mode": "single",
            "date": datetime.fromtimestamp(game["started_at"]).strftime("%Y-%m-%d %H:%M"),
            "startedAt": game["started_at"],
            "endedAt": game["ended_at"],
            "playedSeconds": (game["ended_at"] or 0) - game["started_at"],
            "sold": game["sold"],
            "receivedAmount": game["received_amount"],
            "selectedBoxId": game["selected_box_id"],
            "selectedAmount": selected_box["amount"] if selected_box else None,
            "rounds": [
                {
                    "round": r["round"],
                    "opened": r["opened"],
                    "offer": r.get("offer"),
                }
                for r in (game["rounds"] or [])
            ],
            "settlementSequence": game["settlement_sequence"],
            "boxAmounts": sorted(
                [{"boxId": b["id"], "amount": b["amount"]} for b in game["boxes"]],
                key=lambda x: x["boxId"]
            ),
        }
        history = [h for h in history if h["id"] != game["id"]]
        history.insert(0, entry)
        _save_all(history)


def load_all_history():
    with _HISTORY_LOCK:
        return _load_all()


def _load_all():
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def _save_all(history):
    tmp = HISTORY_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)
    os.replace(tmp, HISTORY_FILE)
