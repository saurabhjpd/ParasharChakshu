"""Replay a single historical instant through HTTP and compare every card to extracted PDF text."""

import json
from html import unescape
from unittest.mock import patch

from parashar.api import pdf as renderer
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unicodedata

from fastapi.testclient import TestClient

from parashar.api.app import create_app


def compact(text):
    return "".join(unicodedata.normalize("NFKC", text).split()).replace("\u200d", "").replace("\u200c", "")


def main():
    body = dict(local="1990-05-15T13:00:00", zone="Asia/Singapore", latitude=1.35, longitude=103.82)
    params = dict(as_of_utc="2015-11-03T00:00:00Z", birth_time_interval_minutes=2)
    checks = {}
    inputs = {}
    build = renderer._build_html
    rendered = []

    def capture(*args, **kwargs):
        html = build(*args, **kwargs)
        rendered.append(unescape(html))
        return html
    with patch.object(renderer, "_build_html", capture), TemporaryDirectory() as tmp, TestClient(create_app(db_path=Path(tmp) / "db")) as client:
        result = client.post("/v1/kundali/predictive-matrix", json=body, params=params)
        result.raise_for_status()
        cards = result.json()["bilingual_cards"]
        for lang in ("en", "hi"):
            pdf = client.post("/v1/kundali/report.pdf", json=body,
                              params={**params, "lang": lang, "devanagari_digits": "false"})
            pdf.raise_for_status()
            text = subprocess.check_output(["pdftotext", "-raw", "-", "-"], input=pdf.content).decode()
            inputs[lang] = {key: card["summary"][lang] in rendered[-1] for key, card in cards.items()}
            Path(f"docs/v21/evidence/v21_sample_{lang}.pdf").write_bytes(pdf.content)
            checks[lang] = {key: compact(card["summary"][lang]) in compact(text)
                            for key, card in cards.items()}
            print(lang, sum(checks[lang].values()))
    Path("docs/v21/evidence/pdf_parity.json").write_text(json.dumps(
        {"params": params, "pdf_html_matches": inputs, "pdftotext_matches": checks}, indent=2) + "\n")
    if len(cards) != 20 or not all(all(items.values()) for items in inputs.values()) or not all(checks["en"].values()):
        raise SystemExit("PDF summary mismatch")


if __name__ == "__main__":
    main()
