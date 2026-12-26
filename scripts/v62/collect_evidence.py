"""Fetch public Wikidata claims in serial batches. Stop on rate limits."""

import argparse
import json
import os
import re
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def fetch(ids, cache):
    wanted = sorted(
        q for q in ids if re.fullmatch("Q[1-9][0-9]*", q) and not (cache / (q + ".json")).exists()
    )
    for i in range(0, len(wanted), 40):
        block = wanted[i : i + 40]
        url = "https://www.wikidata.org/w/api.php?" + urlencode(
            {
                "action": "wbgetentities",
                "format": "json",
                "props": "claims",
                "ids": "|".join(block),
                "maxlag": 10,
            }
        )
        req = Request(
            url,
            headers={
                "User-Agent": "ParasharChakshu/1.0 (historical-validation; github.com/saurabhjpd/ParasharChakshu)"
            },
        )
        for attempt in range(4):
            try:
                with urlopen(req, timeout=90) as response:
                    data = json.load(response)
                if data.get("error", {}).get("code") == "maxlag":
                    time.sleep(60)
                    continue
                if "error" in data:
                    raise RuntimeError(data["error"])
                break
            except HTTPError as e:
                if e.code != 429:
                    raise
                pause = e.headers.get("Retry-After", "")
                if pause and not pause.isdigit():
                    raise
                delay = max(int(pause or 0), 90 * 2**attempt)
                print("Rate limited. Waiting", delay, flush=True)
                time.sleep(delay)
        else:
            raise RuntimeError("Rate limit persists")
        for q, row in data["entities"].items():
            if q in block and "claims" in row:
                (cache / (q + ".json")).write_text(json.dumps(row))
        print(i + len(block), len(wanted), flush=True)
        time.sleep(5)


def children(cases, cache):
    result = set()
    for x in cases:
        if not any(o["event_code"] == "FIRST_LIVE_CHILD" for o in x["observations"]):
            continue
        path = cache / (x["group_id"][4:] + ".json")
        if path.parent != cache or not path.is_file():
            continue
        for claim in json.loads(path.read_text())["claims"].get("P40", []):
            q = claim["mainsnak"].get("datavalue", {}).get("value", {}).get("id")
            if q and claim.get("rank") != "deprecated":
                result.add(q)
    return result


if __name__ == "__main__":
    os.umask(0o077)
    p = argparse.ArgumentParser()
    p.add_argument("cases", type=Path)
    p.add_argument("cache", type=Path)
    a = p.parse_args()
    a.cache.mkdir(exist_ok=True)
    cases = json.loads(a.cases.read_text())
    fetch({x["group_id"][4:] for x in cases}, a.cache)
    fetch(children(cases, a.cache), a.cache)
