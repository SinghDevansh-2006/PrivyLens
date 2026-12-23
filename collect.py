"""Live Mozilla collection, with complete-group checkpoints and no user profiles."""
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
import json
import re
import time
import pandas as pd
import requests

API = "https://addons.mozilla.org/api/v5/ratings/rating/"
ADDONS = ["ublock-origin", "adblock-plus", "bitwarden-password-manager",
          "lastpass-password-manager", "adguard-adblocker", "ghostery"]
COLUMNS = ["Review ID", "Extension", "Review Text", "Rating", "Version", "Source URL", "Collected UTC"]


def collect(folder="raw_pages", refresh=False):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    for addon in ADDONS:
        for score, label in [("4,5", "positive"), ("1,2", "negative")]:
            path = folder / f"{addon}_{label}.csv"
            paths.append(path)
            marker = path.with_suffix(".complete.json")
            if path.exists() and marker.exists() and not refresh:
                print("Reusing complete live snapshot:", path.name, flush=True)
                continue
            rows, visited = [], set()
            url, params = API, {"addon": addon, "filter": "without_empty_body", "score": score, "page_size": 50}
            while url:
                parsed = urlparse(url)
                if parsed.scheme != "https" or parsed.netloc != "addons.mozilla.org" or not parsed.path.startswith("/api/v5/ratings/"):
                    raise RuntimeError("Unexpected API pagination URL")
                request_key = (url, str(params))
                if request_key in visited:
                    raise RuntimeError("Repeated API page")
                visited.add(request_key)
                response = requests.get(url, params=params, timeout=30)
                if response.status_code == 429:
                    raise RuntimeError("Mozilla rate limit. Retry after " + response.headers.get("Retry-After", "the limit resets"))
                response.raise_for_status()
                data = response.json()
                for review in data["results"]:
                    body = review.get("body")
                    if not isinstance(body, str) or not body.strip() or review.get("score") not in [int(x) for x in score.split(",")]:
                        continue
                    body = re.sub(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}|https?://\S+", " ", body)
                    version = review.get("version") or {}
                    rows.append({"Review ID": review["id"], "Extension": addon, "Review Text": body,
                                 "Rating": review["score"], "Version": version.get("version"),
                                 "Source URL": API + str(review["id"]) + "/",
                                 "Collected UTC": datetime.now(timezone.utc).isoformat()})
                url, params = data["next"], None
                time.sleep(.5)
            temp = path.with_suffix(".tmp")
            pd.DataFrame(rows, columns=COLUMNS).to_csv(temp, index=False)
            temp.replace(path)
            marker.write_text(json.dumps({"complete": True, "rows": len(rows), "collected_utc": datetime.now(timezone.utc).isoformat()}))
            print(addon, label, len(rows), flush=True)
    return pd.concat([pd.read_csv(p) for p in paths], ignore_index=True)


if __name__ == "__main__":
    collect()
