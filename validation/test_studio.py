"""Opt-in browser evidence, no system profile, downloads, or external requests.
Run in a disposable HOME and set HARDLIGHT_BROWSER_TESTS=1. Uses Playwright's
Python binding to assert DOM observations against the actual packaged file.
"""

import hashlib
import json
import os
from pathlib import Path
import shutil

import pytest

pytestmark = [
    pytest.mark.browser,
    pytest.mark.skipif(os.getenv("HARDLIGHT_BROWSER_TESTS") != "1", reason="explicit local Chrome opt-in required"),
]
FILE = Path(
    os.environ.get("HARDLIGHT_STUDIO", Path(__file__).resolve().parents[1] / "examples" / "studio.html")
).resolve()
SCREEN = os.getenv("HARDLIGHT_SCREEN_DIR")


@pytest.fixture(scope="module")
def engine():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        exe = os.getenv("HARDLIGHT_CHROME") or shutil.which("google-chrome") or shutil.which("chromium")
        assert exe and FILE.is_file()
        b = p.chromium.launch(
            executable_path=exe,
            chromium_sandbox=True,
            args=["--disable-background-networking", "--disable-component-update", "--no-first-run"],
        )
        try:
            print("STUDIO", b.version, hashlib.sha256(FILE.read_bytes()).hexdigest())
            yield b
        finally:
            b.close()


@pytest.fixture
def fresh(engine):
    pages, faults = [], []

    def start(w=1366, h=905, *, route="soundings", reduce=False, touch=False, forced=False):
        c = engine.new_context(
            viewport={"width": w, "height": h},
            device_scale_factor=1,
            offline=True,
            accept_downloads=False,
            service_workers="block",
            reduced_motion="reduce" if reduce else "no-preference",
            forced_colors="active" if forced else "none",
            has_touch=touch,
        )
        pages.append(c)
        p = c.new_page()
        p.set_default_timeout(4900)
        p.on("pageerror", lambda ex: faults.append(str(ex)))
        p.on("console", lambda msg: faults.append(msg.text) if msg.type == "error" else None)
        p.on("request", lambda req: faults.append(req.url) if not req.url.startswith("file:") else None)
        p.goto(FILE.as_uri() + "#" + route)
        p.wait_for_selector("body[data-ready=true]")
        assert p.locator("nav [aria-current]").get_attribute("href") == "#" + route
        assert p.locator(".spread:visible,.notebook:visible").count() == 1
        return p

    yield start
    for ctx in pages:
        ctx.close()
    assert not faults, faults[:3]


def capture(p, name):
    if SCREEN:
        path = Path(SCREEN) / (name + ".png")
        path.parent.mkdir(parents=True, exist_ok=True)
        p.screenshot(path=str(path), full_page=True)


def fits(p):
    v = p.evaluate("""() => {const d=document.documentElement;
      const e=[...document.querySelectorAll('nav a,button,textarea,summary')].filter(a=>a.getClientRects().length>0);
      const bad=e.filter(a=>{const b=a.getBoundingClientRect();return b.width<24||b.height<24||b.left< -1||b.right>innerWidth+1});
      return {w:innerWidth, sw:d.scrollWidth, tinyOrOff:bad.map(a=>a.id||a.textContent.slice(0,35)),n:e.length};}""")
    assert v["n"] >= 4 and not v["tinyOrOff"] and v["sw"] <= v["w"] + 1, v


@pytest.mark.parametrize("width", [320, 375, 390, 414, 590, 768, 835, 1024, 1280, 1440])
def test_reflow_and_real_routes(fresh, width):
    p = fresh(width, 844 if width < 700 else 980, touch=width < 500)
    assert "SoundCloud" in p.locator("#sound-notes").inner_text()
    assert "Quartr" in p.locator("#sound-notes").inner_text()
    assert (
        p.locator("#play").bounding_box()["y"] + p.locator("#play").bounding_box()["height"]
        <= p.viewport_size["height"]
    ), width
    assert p.locator("#play").get_attribute("aria-pressed") == "false"
    fits(p)
    capture(p, "sound-" + str(width))
    for pct in [0, 100, 50]:
        b = p.locator(f'[data-value="{pct}"]')
        if width < 500:
            b.tap()
        else:
            b.click()
        assert p.locator("#balance").input_value() == str(pct)
        assert p.locator("#sea").inner_text() == str(100 - pct) + "%"
        fits(p)
    p.locator("#keep").click()
    p.locator('[data-value="0"]').click()
    assert "kept mix 50%" in p.locator("#audio-state").inner_text()
    p.locator("#recall").click()
    assert p.locator("#balance").input_value() == "50"
    p.locator("#sound-notes summary").first.click()
    assert p.locator("#sound-notes a").first.get_attribute("href").endswith("1365151233/DESIGN.md")
    fits(p)
    for route in ["transfer", "brief"]:
        p.locator('nav a[href="#' + route + '"]').click()
        p.wait_for_selector('section[data-route="' + route + '"]:visible')
        assert p.evaluate("document.activeElement.tagName") == "H1"
        fits(p)
        if width in (320, 390, 1440):
            capture(p, route + "-" + str(width))
    p.go_back()
    p.wait_for_selector("[data-route=transfer]:visible")
    p.go_forward()
    p.wait_for_selector("[data-route=brief]:visible")
    p.locator('nav a[href="#soundings"]').click()
    p.wait_for_selector("#balance:visible")
    assert p.locator("#balance").input_value() == "50"
    p.reload()
    p.wait_for_selector("body[data-ready=true]")
    assert p.locator("#balance").input_value() == "54" and p.locator("#recall").is_hidden()


@pytest.mark.parametrize("reduced", [False, True])
def test_keyboard_drag_cancel_and_audio(fresh, reduced):
    p = fresh(1210, 920, reduce=reduced)
    for _ in range(12):
        p.keyboard.press("Tab")
        if p.evaluate("document.activeElement.id") == "balance":
            break
    assert p.evaluate("document.activeElement.id") == "balance"
    assert p.locator(".scene").evaluate("s=>getComputedStyle(s).outlineStyle") == "solid"
    p.keyboard.press("ArrowRight")
    assert p.locator("#balance").input_value() == "55"
    p.keyboard.press("End")
    assert p.locator("#balance").input_value() == "100"
    p.locator("#keep").focus()
    p.keyboard.press("Space")
    assert "100% Harbor" in p.locator("#audio-state").inner_text()
    p.locator("#balance").focus()
    p.keyboard.press("Home")
    p.keyboard.press("Escape")
    assert p.locator("#balance").input_value() == "100"
    p.locator('[data-value="50"]').click()
    box = p.locator("#balance").bounding_box()
    y = box["y"] + 0.46 * box["height"]
    p.mouse.move(box["x"] + 0.5 * box["width"], y)
    p.mouse.down()
    p.mouse.move(box["x"] + 0.23 * box["width"], y, steps=12)
    assert 20 <= int(p.locator("#balance").input_value()) <= 26
    p.keyboard.press("Escape")
    p.mouse.up()
    assert p.locator("#balance").input_value() == "50"
    p.locator("#play").focus()
    p.keyboard.press("Enter")
    p.wait_for_selector("#play[aria-pressed=true]")
    p.locator('#stamp:text-is("0:01")').wait_for(state="visible")
    assert p.locator("#needle").is_hidden() == reduced
    assert p.locator("#wave0").get_attribute("d") != p.locator("#wave1").get_attribute("d")
    capture(p, "keyboard-" + str(reduced))
    p.locator('nav [href="#transfer"]').click()
    p.wait_for_selector("#receipt:visible")
    assert p.locator("#play").get_attribute("aria-pressed") == "false"
    p.go_back()
    p.wait_for_selector("#balance:visible")
    assert p.locator("#stamp").text_content() == "0:00"


@pytest.mark.parametrize("width", [320, 390, 1440])
def test_uncertain_outcome_does_not_resend(fresh, width):
    p = fresh(width, 905, route="transfer", reduce=width == 320)
    for event, expected, n, k in [
        ("review", "review", 0, 0),
        ("cancel", "ready", 0, 0),
        ("review", "review", 0, 0),
        ("commit", "pending", 1, 1),
        ("repeat", "pending", 1, 1),
        ("timeout", "unknown", 1, 1),
        ("retry", "unknown", 1, 2),
        ("check", "checking", 1, 2),
        ("ack", "success", 1, 2),
    ]:
        action = p.locator('[data-event="' + event + '"]')
        action.focus()
        p.keyboard.press("Enter")
        assert p.locator("#receipt").get_attribute("data-stage") == expected
        assert p.locator("#safe-count").inner_text() == str(n)
        assert p.locator("#risky-count").inner_text() == str(k)
        assert p.locator("#request").inner_text() == ("DEMO-001" if n else "Not sent")
        assert p.locator(".total").is_visible() and p.locator(".recipient").is_visible()
        assert p.evaluate("document.activeElement.id") == "outcome"
        fits(p)
        if event == "retry":
            capture(p, "lost-" + str(width))
    p.locator("[data-event=reset]").click()
    for e in ["review", "commit", "timeout", "check", "decline", "retry", "commit", "ack"]:
        p.locator('[data-event="' + e + '"]').click()
    assert p.locator("#request").inner_text() == "DEMO-002"
    assert p.locator("#receipt").get_attribute("data-stage") == "success"


def test_brief_not_a_canned_demo(fresh):
    p = fresh(route="brief", forced=True, reduce=True)
    for question, scene in [
        ("Make it pop.", "clarify"),
        ("Pick a podcast clip", "listen"),
        ("Open a modal to inspect detail", "overlay"),
        ("Reorder a task queue", "reorder"),
        ("Publish to a production site and celebrate", "control"),
        ("Read this essay on a phone <script>window.unsafe=1</script>", "read"),
    ]:
        p.locator("#problem").fill(question)
        p.locator("#ask button").click()
        report = json.loads(p.locator("#json").text_content())
        assert report["intent"]["scene"] == scene and report["brief"] == question
        assert p.locator("#answer script").count() == 0 and not p.evaluate("Boolean(window.unsafe)")
        fits(p)
    p.locator("#retain").check()
    p.locator("#less").check()
    p.locator(".suggest button").nth(1).click()
    report = json.loads(p.locator("#json").text_content())
    assert report["motion"]["settle_ms"] == 0 and report["intent"]["preserve"]
    assert "proposed_colors" not in report["visual"]
    capture(p, "forced")


def test_embedded_compatibility_with_legacy_worksheet(fresh):
    p = fresh(390, 844)
    p.locator("button[data-use=sound-prompt]").click()
    p.wait_for_selector("#problem:visible")
    report = json.loads(p.locator("#json").text_content())
    assert report["rehearsal"]["events"] == ["preview", "cancel"]
    p.locator('nav a[href="#transfer"]').click()
    p.locator("button[data-use=pay-prompt]").click()
    report = json.loads(p.locator("#json").text_content())
    assert report["rehearsal"]["events"] == ["review", "commit", "timeout", "retry"]
    assert report["rehearsal"]["counterexample"]["requests"] == 2 and report["rehearsal"]["expected"]["requests"] == 1
    assert report["motion"]["role"] == "none"
    p.locator("#problem").fill(" ")
    p.locator("#ask button").click()
    assert not json.loads(p.locator("#json").text_content())["ok"]
    p.locator(".suggest button").first.click()
    assert json.loads(p.locator("#json").text_content())["intent"]["scene"] == "filter"
    fits(p)


@pytest.mark.parametrize("width", [320, 390, 1280])
def test_review_uses_only_supplied_observations(fresh, width):
    p = fresh(width, 840, route="brief")
    p.locator(".review-open>summary").click()
    p.locator("#sample").click()
    packet = json.loads(p.locator("#json").text_content())
    assert packet["review"]["verdict"] == "revise", packet
    assert {x["rule"] for x in packet["source_findings"]} == {
        "blanket-motion",
        "hover-only-action",
        "illegible-tiny-text",
        "pointer-only-control",
    }
    assert p.locator("#answer .judgment").is_visible()
    assert "onclick" not in p.locator("#json").text_content()
    fits(p)
    capture(p, "critique-" + str(width))
    p.locator("#source").fill('<button aria-label="Choose">Choose</button><script>globalThis.unsafe=true;</script>')
    p.locator("#keys").select_option("no")
    p.locator("#quiet").select_option("yes")
    p.locator("#review").click()
    result = json.loads(p.locator("#json").text_content())
    assert result["review"]["blockers"][0]["check"] == "keyboard" and not result["source_findings"]
    assert not p.evaluate("Boolean(window.unsafe)")
    p.locator("#keys").select_option("yes")
    p.locator("#review").click()
    assert json.loads(p.locator("#json").text_content())["review"]["verdict"] == "partial"
    p.locator("#clear").click()
    assert not p.locator("#source").input_value()
    assert "review" not in json.loads(p.locator("#json").text_content())
    fits(p)


def test_zoom_and_actual_preferences(fresh):
    p = fresh(320, 860, touch=True)
    p.evaluate("document.documentElement.style.fontSize='200%'")
    fits(p)
    p.locator('[data-value="100"]').tap()
    fits(p)
    p.locator("#keep").tap()
    fits(p)
    p.emulate_media(reduced_motion="reduce", forced_colors="active")
    assert p.locator("#needle").is_hidden()
    assert p.locator(".handle").evaluate("el=>getComputedStyle(el).transitionDuration") == "0s"
    p.locator('nav a[href="#transfer"]').tap()
    p.wait_for_selector("#receipt:visible")
    fits(p)
    p.locator("[data-event=review]").tap()
    p.locator("[data-event=commit]").tap()
    p.locator("[data-event=timeout]").tap()
    fits(p)
    p.locator('nav a[href="#brief"]').tap()
    p.wait_for_selector("#problem:visible")
    fits(p)
    p.locator("#problem").fill(
        "Compare this delivery schedule in a narrow panel. " + ("VeryLongTitleWithoutSpaces" * 65)
    )
    p.locator("#ask button").tap()
    fits(p)


def test_tiny_phone_focus_and_activation_fallback(fresh):
    p = fresh(375, 812, touch=True)
    # Exercise an environment failure, not a replacement of the engine under test.
    p.evaluate("globalThis.AudioContext=undefined")
    p.locator("#play").tap()
    p.locator("#audio-state").get_by_text("Audio unavailable", exact=False).or_(
        p.locator('#audio-state:has-text("Audio unavailable")')
    ).first.wait_for()
    assert not p.locator("#play").is_disabled()
    p.locator(".listen-notes summary").first.tap()
    p.locator('[data-value="0"]').tap()
    p.locator("#keep").tap()
    assert "100% Open sea" in p.locator("#audio-state").inner_text()
    fits(p)


def test_escape_cancels_even_when_finger_keeps_moving(fresh):
    p = fresh()
    p.locator("#keep").click()
    bounds = p.locator("#balance").bounding_box()

    def move(x):
        p.mouse.move(bounds["x"] + bounds["width"] * x, bounds["y"] + bounds["height"] * 0.45, steps=4)

    move(0.54)
    p.mouse.down()
    move(0.21)
    assert p.locator("#balance").input_value() != "54"
    p.keyboard.press("Escape")
    move(0.85)
    p.mouse.up()
    assert p.locator("#balance").input_value() == "54"
    p.keyboard.press("ArrowRight")
    assert p.locator("#balance").input_value() == "55"
    p.locator("#recall").click()
    assert p.locator("#balance").input_value() == "54"


@pytest.mark.parametrize("width", [320, 390, 1270])
def test_playable_probe_driven_by_current_brief(fresh, width):
    p = fresh(width, 855, route="brief", touch=width < 500)
    p.locator("#problem").fill("People keep clicking twice on save.")
    p.locator("#ask button").click()
    assert p.locator("#experiment").is_visible()
    assert p.locator("#scenario").input_value() == "duplicate"
    p.locator("#step").click()
    assert "pending" in p.locator("#proposed").inner_text().lower()
    p.locator("#step").click()
    assert "1 sent" in p.locator("#proposed").inner_text()
    assert "2 sent" in p.locator("#competing").inner_text()
    assert p.locator("#step").is_disabled()
    p.locator("#scenario").select_option("timed-success")
    assert "Ready" in p.locator("#proposed").inner_text()
    p.locator("#step").click()
    p.locator("#step").click()
    assert "pending" in p.locator("#proposed").inner_text().lower()
    assert "success" in p.locator("#competing").inner_text().lower()
    p.locator("#rewind").click()
    assert p.locator("#step").is_enabled()
    p.locator("#problem").fill("Keep a session-only draft note in the visit.")
    p.locator("#ask button").click()
    assert p.locator("#scenario").locator("option[value=duplicate]").count() == 0
    p.locator("#scenario").select_option("persist-draft")
    p.locator("#step").click()
    p.locator("#step").click()
    assert "Ready" in p.locator("#proposed").inner_text() and "Draft" in p.locator("#competing").inner_text()
    assert "0 sent" in p.locator("#competing").inner_text()
    fits(p)
    capture(p, "probe-" + str(width))
    p.locator(".suggest button").last.click()
    assert p.locator("#experiment").is_hidden()


def test_trace_review_and_token_binding(fresh):
    p = fresh(390, 844, route="brief", touch=True)
    p.locator("#problem").fill("Choose one sound from a library")
    p.locator(".review-open>summary").click()
    assert p.locator("#trace").is_visible()
    p.locator("#trace").fill(
        '[{"event":"preview","state":"preview"},{"event":"cancel","state":"ready","kept":"candidate"}]'
    )
    p.locator("#token").fill("--ink")
    p.locator("#component").fill("SoundChooser")
    p.locator("#review").click()
    report = json.loads(p.locator("#json").text_content())
    assert report["review"]["first_difference"] == 1 and report["review"]["verdict"] == "revise"
    assert report["visual"]["bind"]["text"] == "--ink" and report["visual"]["reuse"] == ["SoundChooser"]
    assert p.locator("#answer").get_by_text("candidate; expected initial", exact=False).count() > 0
    fits(p)
    p.locator("#trace").fill("[{]")
    p.locator("#review").click()
    assert p.locator("#answer [role=alert]").is_visible() and not json.loads(p.locator("#json").text_content())["ok"]
    p.locator("#clear").click()
    assert p.locator("#trace").input_value() == "" and p.locator("#component").input_value() == ""
    assert "review" not in json.loads(p.locator("#json").text_content())


def test_skip_link_retains_current_view(fresh):
    p = fresh(375, 814, route="transfer")
    p.keyboard.press("Tab")
    assert p.evaluate("document.activeElement.className") == "skip"
    p.keyboard.press("Enter")
    assert p.locator("[data-route=transfer]").is_visible()
    assert p.evaluate("document.activeElement.id") == "main" and p.url.endswith("#transfer")


@pytest.mark.parametrize("width", [320, 1366])
def test_fee_change_reopens_review_without_sending(fresh, width):
    p = fresh(width, 900, route="transfer", touch=width < 500)

    def act(e):
        b = p.locator('[data-event="' + e + '"]')
        assert b.is_visible(), e
        if width < 500:
            b.tap()
        else:
            b.focus()
            p.keyboard.press("Enter")
        assert p.evaluate("document.activeElement.id") == "outcome"
        fits(p)

    act("review")
    act("edit")
    assert p.locator("#receipt").get_attribute("data-stage") == "draft"
    assert not p.locator("[data-event=commit]").count()
    assert p.locator("#safe-count").inner_text() == "0"
    assert "$48.80" in p.locator(".total").inner_text() and "Fee $0.80" in p.locator(".total").inner_text()
    p.locator('nav a[href="#brief"]').click()
    p.wait_for_selector("#problem:visible")
    p.go_back()
    p.wait_for_selector("#receipt:visible")
    assert not p.locator("[data-event=commit]").count()
    capture(p, "fee-" + str(width))
    act("review")
    act("commit")
    act("cancel")
    assert p.locator("#receipt").get_attribute("data-stage") == "pending"
    assert "cancel" in p.locator("#tip").inner_text().lower()
    act("timeout")
    act("retry")
    act("check")
    act("ack")
    assert p.locator("#safe-count").inner_text() == "1" and p.locator("#risky-count").inner_text() == "2"
    assert not p.locator("[data-event=cancel]").count()
    assert "$48.80" in p.locator(".total").inner_text()
    act("reset")
    assert "$48.00" in p.locator(".total").inner_text()


def test_generated_kit_tracks_current_input_and_matches_native(fresh):
    import subprocess

    p = fresh(390, 850, route="brief")
    for q in [
        "Search by receipt number",
        "Adjust the tone of a photograph.",
        "Choose a calendar date on mobile.",
        "Keep a session-only draft.",
        "Monitor an incident timeline.",
        "Make it pop.",
        "Send money on a flaky connection.",
        "Read a field journal.",
        "Choose an audio track for tonight.",
        "Compare two plans.",
        "Move a task by dragging a row.",
        "Publish to production.",
        "A cinematic portfolio of light sculptures.",
    ]:
        p.locator("#problem").fill(q)
        p.locator("#ask button").click()
        packet = json.loads(p.locator("#json").text_content())
        cmd = [str(Path(__file__).resolve().parents[1] / "bin/hardlight"), "rehearse", q, "--full"]
        native = json.loads(subprocess.run(cmd, capture_output=True, timeout=8, check=True).stdout)
        assert native == packet
        if "implementation" in packet:
            kit = p.locator("#answer .seed")
            assert kit.count() == 1
            kit.locator("summary").click()
            fits(p)
            assert kit.locator("pre").text_content() == native["implementation"]["css"]
            assert native["implementation"]["structure"] in kit.inner_text()
        else:
            assert packet["intent"]["scene"] == "clarify" and not p.locator("#answer .seed").count()


@pytest.mark.parametrize("width", [320, 390, 1024, 1440])
def test_seam_matches_level_and_time(fresh, width):
    p = fresh(width, 900, reduce=False)
    b = p.locator("#scene").bounding_box()

    def verify(expected):
        seam = p.locator(".seam").bounding_box()
        ratio = 100 * (seam["x"] + seam["width"] / 2 - b["x"]) / b["width"]
        assert abs(ratio - expected) < 0.12, (width, ratio, expected)
        assert (
            int(p.locator("#harbor").inner_text().strip("%")) == expected
            and int(p.locator("#sea").inner_text().strip("%")) == 100 - expected
        )
        assert p.locator("#balance").input_value() == str(expected)
        return [p.locator("#wave" + str(i)).evaluate("p=>Number(getComputedStyle(p).opacity)") for i in [0, 1]]

    middle = verify(54)
    assert middle[0] > middle[1]
    for pct in (0, 50, 100):
        p.locator('[data-value="' + str(pct) + '"]').click()
        alpha = verify(pct)
        assert (alpha[0] > alpha[1]) == (pct > 50) and (alpha[0] == alpha[1]) == (pct == 50)
    p.locator("#play").click()
    p.locator('#stamp:text-is("0:01")').wait_for()
    assert p.locator("#needle").bounding_box()["x"] > p.locator(".tracks").bounding_box()["x"]
    p.locator("#play").click()
    assert p.locator("#stamp").inner_text() == "0:00"
    print("Seam verified", width, "54, 0, 50, 100%; playback advance and stop")
