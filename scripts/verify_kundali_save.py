"""Save a real device profile and a private test account on a local instance.

Use a new mode-0700 directory for --state and reuse it with --reload-only after
a server restart. It contains private browser storage and QA credentials.
"""

import argparse
import json
import os
import secrets
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

NAME = "Ranchi 1985"


def check_profile(page):
    options = page.locator("#quick-saved-select option").filter(has_text=NAME)
    expect(options).to_have_count(1)
    page.select_option("#gender", "F")
    page.fill("#place-q", "Delhi")
    with page.expect_response(
        lambda res: (
            res.url.endswith("/v1/kundali") and res.request.post_data_json.get("name") == NAME
        )
    ) as result:
        page.select_option("#quick-saved-select", options.first.get_attribute("value"))
    assert result.value.ok
    birth = result.value.request.post_data_json
    for key, value in {
        "gender": "M",
        "local": "1985-07-04T09:10:00",
        "latitude": 23.3432,
        "longitude": 85.3094,
        "place_name": "Ranchi, IN",
        "zone": "Asia/Kolkata",
    }.items():
        assert birth[key] == value, key
    assert page.input_value("#place-q") == birth["place_name"]


def verify(port, state, reload_only):
    os.umask(0o077)
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    assert not state.stat().st_mode & 0o077
    credentials = state / "qa.json"
    snapshot = state / "guest.json"
    if not reload_only:
        with credentials.open("x") as out:
            json.dump(["qa-" + secrets.token_hex(10), secrets.token_urlsafe(28)], out)
    username, password = json.loads(credentials.read_text())
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        expect.set_options(timeout=90000)

        def visit(storage=None):
            ctx = browser.new_context(storage_state=storage)
            p = ctx.new_page()
            p.set_default_timeout(90000)
            p.route("https://**/*", lambda r: r.abort())
            p.on("pageerror", lambda exc: print("Browser error", str(exc)[:120], flush=True))
            p.goto(f"http://127.0.0.1:{port}/", wait_until="domcontentloaded")
            expect(p.locator("#library-mode")).not_to_be_empty()
            assert not p.locator("#library-token").count()
            return p

        def sign_in(page, action):
            page.locator("#library-access summary").click()
            page.fill("#account-user", username)
            page.fill("#account-password", password)
            with page.expect_response(lambda r: r.url.endswith("/account/" + action)) as r:
                page.click("#account-" + action)
            assert r.value.ok, r.value.status
            expect(page.locator("#library-mode")).to_contain_text(username)

        guest = visit(snapshot if reload_only else None)
        posts = []
        guest.on("request", lambda r: posts.append(r.url) if "/library/kundalis" in r.url else None)
        if not reload_only:
            guest.fill("#name", NAME)
            guest.fill("#local", "1985-07-04T09:10")
            guest.select_option("#gender", "M")
            guest.fill("#place-q", "Ranchi")
            guest.locator("#place-opt-0").click()
            guest.click("#btn-save-quick")
            expect(guest.locator("#quick-saved-select option")).to_have_count(2)
            guest.context.storage_state(path=snapshot)
            guest.reload(wait_until="domcontentloaded")
        check_profile(guest)
        assert not posts, "guest accessed server library"
        print("PASS device storage, reload and recalculation", flush=True)
        if not reload_only:
            sign_in(guest, "register")
            expect(guest.locator("#quick-saved-select option")).to_have_count(1)
            guest.click("#m-reports")
            with guest.expect_response(
                lambda r: r.url.endswith("/account/library/kundalis") and r.request.method == "POST"
            ) as saved:
                guest.locator('button[onclick="saveCurrentKundali()"]').click()
            assert saved.value.ok
            expect(guest.locator("#quick-saved-select option")).to_have_count(2)
            print("PASS private save", saved.value.json()["id"], flush=True)
            with guest.expect_navigation(wait_until="domcontentloaded"):
                guest.click("#account-logout")
            expect(guest.locator("#quick-saved-select option[value^='G-']")).to_have_count(1)
        account = visit()
        expect(account.locator("#quick-saved-select option")).to_have_count(1)
        sign_in(account, "login")
        expect(account.locator("#quick-saved-select option[value^='KP-']")).to_have_count(1)
        account.reload(wait_until="domcontentloaded")
        check_profile(account)
        print("PASS independent browser login, reload and recalculation", flush=True)
        browser.close()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port", type=int, required=True)
    p.add_argument("--state", type=Path, required=True)
    p.add_argument("--reload-only", action="store_true")
    args = p.parse_args()
    verify(args.port, args.state, args.reload_only)
