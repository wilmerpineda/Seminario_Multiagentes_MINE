from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def entries(value: object) -> list[dict]:
    if value is None:
        return []
    raw = value if isinstance(value, list) else [value]
    return [item if isinstance(item, dict) else {"path": item} for item in raw]


def main() -> None:
    config = json.loads((ROOT / "release.json").read_text(encoding="utf-8"))
    weeks = config.get("weeks", [])
    assert weeks, "release.json debe contener al menos una semana"
    assert [week["week"] for week in weeks] == list(range(1, len(weeks) + 1))
    for week in weeks:
        assert week["status"] in {"draft", "hidden", "released"}
        if week.get("release_date") is not None:
            dt.date.fromisoformat(week["release_date"])
        if week["status"] == "released":
            assert week.get("release_date"), "Una semana released requiere release_date"
        for key in ("slides", "notebook", "lab", "extras"):
            for item in entries(week.get(key)):
                path = item["path"]
                assert (ROOT / path).exists(), f"Falta {path}"
                if isinstance(item, dict) and key != "notebook":
                    assert item.get("label"), f"Falta etiqueta para {path}"
    print(f"release.json válido: {len(weeks)} semana(s)")


if __name__ == "__main__":
    main()
