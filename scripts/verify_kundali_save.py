"""Browser smoke test. Intentionally saves one Ranchi record in the specified local app."""

import argparse
import os
import sys

from playwright.sync_api import sync_playwright


def verify(port, reload_only):
    token = sys.stdin.readline().strip()
    if not token:
        raise ValueError("Supply a signed library user token via stdin")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        page = browser.new_page()
        page.set_default_timeout(45000)
        page.route("https://**/*", lambda route: route.abort())
        page.goto(f"http://127.0.0.1:{port}/", wait_until="domcontentloaded")
        page.wait_for_selector("#library-token")
        if not reload_only:
            page.fill("#name", "Ranchi 1985")
            page.fill("#local", "1985-07-04T09:10")
            page.select_option("#gender", "M")
            page.fill("#place-q", "Ranchi")
            page.locator("#place-opt-0").click()
            with page.expect_response(
                lambda res: res.request.method == "POST" and res.url.endswith("/library/kundalis")
            ) as denied:
                page.click("#btn-save-quick")
            assert denied.value.status == 401
            assert page.locator("#library-message").inner_text()
        page.fill("#library-token", token)
        page.click("#library-connect")
        page.locator("#library-token").wait_for(state="hidden")
        opts = page.locator("#quick-saved-select option").filter(
            has_text="Ranchi 1985 (1985-07-04)"
        )
        if not reload_only:
            assert opts.count() == 0, "Existing record. Use --reload-only"
            with page.expect_response(
                lambda res: res.request.method == "POST" and res.url.endswith("/library/kundalis")
            ) as response:
                page.click("#btn-save-quick")
            assert response.value.ok, response.value.status
            opts.first.wait_for(state="attached")
            print("Saved", response.value.json()["id"], flush=True)
        page.reload(wait_until="domcontentloaded")
        opts.first.wait_for(state="attached")
        assert opts.count() == 1
        page.select_option("#gender", "F")
        page.fill("#place-q", "Delhi")
        with page.expect_response(
            lambda res: (
                res.url.endswith("/v1/kundali")
                and res.request.post_data_json.get("name") == "Ranchi 1985"
            )
        ) as recalc:
            page.select_option("#quick-saved-select", opts.first.get_attribute("value"))
        assert recalc.value.ok
        values = recalc.value.request.post_data_json
        for key, expected in {
            "gender": "M",
            "local": "1985-07-04T09:10:00",
            "zone": "Asia/Kolkata",
            "latitude": 23.3432,
            "longitude": 85.3094,
            "place_name": "Ranchi, IN",
        }.items():
            assert values[key] == expected, key
        assert page.input_value("#place-q") == values["place_name"]
        print("PASS restored profile and recalculated Ranchi chart")
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--reload-only", action="store_true")
    args = parser.parse_args()
    verify(args.port, args.reload_only)
