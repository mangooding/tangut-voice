"""Exercise the same standalone reader locally or via anonymous HTTPS.

Run with Playwright Python and installed Chrome/Edge. Mobile profiles run on
desktop Chrome. They cannot attest to iOS, Android, IMEs or loudspeakers.
"""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import platform

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PROFILES = {
    "chrome": ("chrome", None),
    "edge": ("msedge", None),
    "pixel": ("chrome", "Pixel 7"),
    "iphone": ("chrome", "iPhone 15"),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def font_check(page, text):
    # CSS.getPlatformFontsForNode reports actual fonts used for text layout,
    # including fallback. Build one ordinary text node in the reader's font.
    page.evaluate("""async text => {
        const probe = document.createElement('div');
        probe.id = 'inventory-probe';
        probe.style.fontFamily = getComputedStyle(document.querySelector('#head .glyph')).fontFamily;
        probe.style.overflowWrap = 'anywhere';
        probe.textContent = text;
        document.body.append(probe);
        probe.getBoundingClientRect();
        await document.fonts.ready;
    }""", text)
    session = page.context.new_cdp_session(page)
    try:
        session.send("DOM.enable")
        session.send("CSS.enable")
        root = session.send("DOM.getDocument")["root"]["nodeId"]
        node = session.send("DOM.querySelector", {"nodeId": root, "selector": "#inventory-probe"})
        fonts = session.send("CSS.getPlatformFontsForNode", node)["fonts"]
    finally:
        session.detach()
        page.locator("#inventory-probe").evaluate("el => el.remove()")
    require(len(fonts) == 1 and fonts[0]["isCustomFont"] and
            fonts[0]["postScriptName"] in {"NotoSerifTangut-Regular", "TangutVoiceSerif-Regular"} and
            fonts[0]["glyphCount"] == len(text), f"Unexpected rendered fonts: {fonts}")
    return fonts[0]


def check_width(page):
    overflow = page.evaluate("document.documentElement.scrollWidth - innerWidth")
    require(overflow <= 1, f"Horizontal page overflow: {overflow}px")


def expect_result(page, char):
    page.wait_for_function("""char => document.querySelector('#head .glyph')?.innerText.trim() === char
        && document.querySelector('#head .glyph').getClientRects().length > 0
        && document.querySelector('#menu .active')?.textContent.includes(char)""", arg=char)
    check_width(page)


def check_search(page, code):
    query = page.locator("#query")
    query.fill("")
    query.press_sequentially(code)
    char = chr(int(code[2:], 16))
    expect_result(page, char)
    # Explicitly keep clipboard events inside the page. OS clipboard ownership
    # and contents must not change when this test runs on someone's desktop.
    copied = page.locator("#head .glyph").evaluate_handle("""el => {
        const selection = getSelection();
        selection.selectAllChildren(el);
        const data = new DataTransfer();
        const emit = (target, type) => target.dispatchEvent(new ClipboardEvent(type,
            {clipboardData:data, bubbles:true, cancelable:true}));
        el.addEventListener('copy', event => {
            event.clipboardData.setData('text/plain', selection.toString());
        }, {once:true});
        emit(el, 'copy');
        selection.removeAllRanges();
        return data;
    }""")
    page.locator("#reset").click()
    query.focus()
    pasted = query.evaluate("""(input, data) => {
        let text;
        input.addEventListener('paste', event => {
            text = event.clipboardData.getData('text/plain');
        }, {once:true});
        input.dispatchEvent(new ClipboardEvent('paste',
            {clipboardData:data, bubbles:true, cancelable:true}));
        return text;
    }""", copied)
    copied.dispose()
    require(pasted == char, f"Selection round trip failed for {code}")
    page.keyboard.insert_text(pasted)
    require(query.input_value() == char, f"Unicode input failed for {code}")
    expect_result(page, char)
    page.locator("#reset").click()


def check_audio(page, profile):
    # Observe the reader's Audio instance directly, without replacing play()
    # or triggering synthetic ended events.
    page.evaluate("""() => {
        window.audioEnds = [];
        player.addEventListener('ended', event => {
            if (event.isTrusted && player.ended && player.currentTime > 0)
                audioEnds.push(Math.round(player.duration * 1000));
        });
    }""")
    page.locator("#filter").select_option("all")
    for mode, count in [("normal", 3), ("flat", 6), ("candidate", 9)]:
        page.locator("#" + mode).click()
        page.locator("#sequence").click()
        page.wait_for_function("""count => window.audioEnds.length === count &&
            document.querySelector('#status').textContent.includes('播放完毕')""", arg=count)
    page.locator("#reset").click()
    page.locator("#filter").select_option("playable")
    require(page.evaluate("pool.length") == 6026, "Playable count mismatch")
    page.locator("#query").fill("U+17002")
    expect_result(page, chr(0x17002))
    page.locator("#listenBoth").click()
    page.wait_for_function("audioEnds.length === 11 && document.querySelector('#status').textContent.includes('播放完毕')")
    page.locator("#query").fill("U+17070")
    expect_result(page, chr(0x17070))
    page.locator('[data-clip="3"]').click()
    page.wait_for_function("audioEnds.length === 12 && document.querySelector('#status').textContent.includes('播放完毕')")
    page.locator("#reset").click()
    page.locator("#query").fill("U+18D20")
    expect_result(page, chr(0x18D20))
    require(not page.locator("#cols button").count() and page.locator("#libraryControls").is_hidden(), "Silent entry offers audio")
    page.locator("#query").fill("U+187F0")
    expect_result(page, chr(0x187F0))
    require(page.locator('#notes a[href$="tn42-2.pdf#page=17"]').count()==1 and
            page.locator("#cols button").count()==0, "Check the vajra source and abstention")
    page.locator("#recentBtn").click()
    expect_result(page, chr(0x173CC))
    require(page.evaluate("pool.length") == 20, "Recovery filter mismatch")
    page.locator('[data-clip="3"]').click()
    page.wait_for_function("audioEnds.length===13 && player.ended")
    page.locator("#query").fill("U+18D1F")
    expect_result(page, chr(0x18D1F))
    require(page.locator('#notes a[href*="n5303"]').count()==1,"Missing source")
    page.locator('[data-clip="3"]').click()
    page.wait_for_function("audioEnds.length===14 && player.ended")
    page.locator("#labBtn").click()
    expect_result(page, chr(0x1732D))
    page.locator("#labPlayers .primary").click()
    page.wait_for_function("audioEnds.length===16 && player.ended")
    if profile in ("chrome", "iphone"):
        page.screenshot(path=ROOT / f"output/playwright/{profile}-lab.png",full_page=True)
    page.locator("#labChoices button").last.click()
    expect_result(page, chr(0x175DA))
    page.locator("#labPlayers .primary").click()
    page.wait_for_function("audioEnds.length===20 && player.ended")
    page.locator("#witnessBtn").click()
    expect_result(page, chr(0x187EF))
    require(page.locator("#cols button").count()==0, "Version comparison counted as reading")
    page.locator("#contextActions .primary").click()
    page.wait_for_function("audioEnds.length===22 && player.ended")
    if profile in ("chrome","iphone"):
        page.screenshot(path=ROOT / f"output/playwright/{profile}-editions.png",full_page=True)
    page.locator("#query").fill("U+187F0")
    expect_result(page, chr(0x187F0))
    page.locator("#contextActions button").first.click()
    page.wait_for_function("audioEnds.length===25 && player.ended")
    page.locator("#query").fill("U+18D0F")
    expect_result(page, chr(0x18D0F))
    require(page.locator("#cols button").count()==0, "Substitution counted as reading")
    page.locator("#contextActions button").first.click()
    page.wait_for_function("audioEnds.length===26 && player.ended")
    page.locator("#reset").click()
    page.locator("#query").fill("⁴??")
    expect_result(page, chr(0x171E5))
    require(all(x in page.locator("#cols").inner_text() for x in ["等别未定","入声"]), "False grade")
    page.locator("#testBtn").click()
    page.locator("#testType").select_option("tense")
    choices=page.locator("#testChoices button")
    for i in range(3):
        require(choices.first.is_disabled(),"Answer enabled too soon")
        page.locator("#testPlayers button").nth(i).click()
        page.wait_for_function("i=>heard.size===i && audioEnds.length===26+i",arg=i+1)
    require(page.evaluate("deck.length===6 && player.ended") and choices.last.is_enabled(),"Failed ABX")
    require(page.locator("#testDialog").evaluate("el=>el.scrollWidth<=el.clientWidth+1"),"ABX overflow")
    if profile in ("chrome","iphone"):
        page.screenshot(path=ROOT / f"output/playwright/{profile}-abx.png")
    choices.last.click()
    require(page.evaluate("results[0].match===null"), "Abstention counted as match")
    page.locator("#testNext").click()
    require(choices.first.is_disabled(), "Stale answer")
    page.locator("#testType").select_option("ng")
    page.locator("#testMode").select_option("window")
    require(page.evaluate("results.length===0 && deck.length===16"),"Failed reset")
    for i in range(3):
        page.locator("#testPlayers button").nth(i).click()
        page.wait_for_function("i=>heard.size===i && audioEnds.length===29+i",arg=i+1)
    require(page.evaluate("audioEnds.slice(-3).every(v=>v===160)"),"Window duration changed")
    choices.first.click()
    require(page.evaluate("results[0].mode==='window'"),"Window label")
    require("起音正向" in page.locator("#testAnswer").inner_text(),"No spectrum evidence")
    page.locator("#closeTest").click()
    page.wait_for_function("deck.length===0 && results.length===0")
    page.locator("#reset").click()
    require(page.locator("#lab").is_hidden(), "Stale study")
    page.locator("#tailBtn").click()
    expect_result(page, chr(0x18403))
    page.locator("#tailPlayers .primary").click()
    page.wait_for_function("audioEnds.length===35 && player.ended")
    require(page.evaluate("new Set(audioEnds.slice(-3)).size===1"),"Tail length changed")
    if profile in ("iphone","chrome"):
        page.screenshot(path=ROOT / f"output/playwright/{profile}-tail.png", full_page=True)
    page.locator("#tailOther").click()
    expect_result(page, chr(0x17D36))
    page.locator('[data-clip="3"]').click()
    page.wait_for_function("audioEnds.length===36 && player.ended")
    page.locator("#locusBtn").click()
    expect_result(page, chr(0x170D0))
    require(page.locator("#cols button").count()==0 and page.locator("#tailCard").is_hidden(),
            "Position-only case leaked")
    page.locator("#contextActions button").first.click()
    page.wait_for_function("audioEnds.length===37 && player.ended")
    if profile in ("iphone","chrome"):
        page.screenshot(path=ROOT / f"output/playwright/{profile}-locus.png", full_page=True)
    page.locator("#query").fill("19A24")
    expect_result(page, chr(0x17315))
    require("上声" in page.locator("#cols").inner_text(),"Missing tone class")
    page.locator("#reset").click()
    page.locator("#sixBtn").click()
    expect_result(page, chr(0x173cd))
    require(page.evaluate("pool.length")==19 and page.locator("#sixCard").is_visible(),"Source review")
    page.locator("#sixPlay .primary").click()
    page.wait_for_function("audioEnds.length===42 && player.ended")
    for offset,code in enumerate(("U+17B3D","U+18166"),43):
        page.locator("#sixSwitch button").filter(has_text=chr(int(code[2:],16))).click()
        expect_result(page,chr(int(code[2:],16)))
        page.locator('[data-clip="3"]').click()
        page.wait_for_function("n=>audioEnds.length===n && player.ended",arg=offset)
    if profile in ("iphone","chrome"):
        page.screenshot(path=ROOT / f"output/playwright/{profile}-six.png", full_page=True)
    page.locator("#clauseBtn").click()
    require(page.evaluate("pool.length")==54,"Clauson filter")
    page.locator("#query").fill("#5276")
    expect_result(page, chr(0x17252))
    require("1935" in page.locator("#notes").inner_text() and page.locator("#sixCard").is_hidden() and
            page.locator("#cols button").count()==0, "Spurious reading from error")
    page.locator("#onsetBtn").click()
    page.locator("#onsetSet").select_option("pl:u")
    page.locator("#onsetPlay .primary").click()
    page.wait_for_function("audioEnds.length===46 && player.ended")
    require(page.evaluate("audioEnds.slice(-2).every(v=>Math.abs(v-160)<=1)"), "Wrong window durations")
    if profile in ("iphone","chrome"):
        page.screenshot(path=ROOT / f"output/playwright/{profile}-onset6.png",full_page=True)
    page.locator("#onsetMode").select_option("sounds")
    page.locator("#onsetPlay button").nth(1).click()
    page.wait_for_function("audioEnds.length===48 && player.ended")
    require(page.evaluate("audioEnds.slice(-2).every(v=>v>=280)"),"Expected full syllables")
    page.locator("#crossPlay button").nth(1).click()
    page.wait_for_function("audioEnds.length===50 && player.ended")
    page.locator("#reset").click()
    require(page.locator("#onset6").is_hidden(),"Onset panel stale")
    page.locator("#poemBtn").click()
    page.locator("#poemDialog").wait_for()
    require(page.locator("#lines button").count() == 34, "Incomplete recitation")
    if profile in ("iphone", "chrome"):
        page.screenshot(path=ROOT / f"output/playwright/{profile}-recitation.png")
    require(page.evaluate("document.querySelector('#poemDialog').scrollWidth <= document.querySelector('#poemDialog').clientWidth+1"), "Recitation overflow")
    recording = page.locator("#recitation")
    recording.evaluate("a => a.play()")
    page.wait_for_function("document.querySelector('#recitation').currentTime > 0.15")
    duration = recording.evaluate("a => a.duration")
    require(14 < duration < 15, "MP3 playback failed")
    page.locator("#lines button").first.click()
    page.wait_for_function("document.querySelector('#head .glyph').textContent === '𘀍'")
    return page.evaluate("window.audioEnds"), duration


def run(pw, profile, url, text, search_codes):
    channel, device = PROFILES[profile]
    options = pw.devices[device] if device else {"viewport": {"width": 1366, "height": 900}}
    browser = pw.chromium.launch(channel=channel)
    try:
        page = browser.new_page(**options)
        page.set_default_timeout(25000)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        response = page.goto(url, timeout=60000)
        require(response and response.status == 200, "Expected HTTP 200 or a local file")
        # The single-file download exceeds Chromium's response body cache.
        # Hash that exact local file, or the browser response on HTTPS.
        local = url == (ROOT / "index.html").as_uri()
        html_hash = sha256((ROOT / "index.html").read_bytes() if local else response.body()).hexdigest()
        page.locator("#head .glyph").wait_for()
        font = font_check(page, text)
        check_width(page)
        page.screenshot(path=ROOT / f"output/playwright/{profile}.png", full_page=True)
        for code in search_codes:
            check_search(page, code)
        require(not page.evaluate("performance.getEntriesByType('resource').some(r=>/\\.(mp3|wav)$/.test(r.name))"),
                "Unexpected media preload")
        ended, seconds = check_audio(page, profile)
        require(not errors, f"JavaScript errors: {errors}")
        return {
            "channel": channel, "version": browser.version,
            "emulated_device": device, "viewport_css_px": page.viewport_size,
            "status": response.status, "html_sha256": html_hash,
            "hash_source": "local file" if local else "HTTP response",
            "rendered_font": font, "search_by_code_and_char": search_codes,
            "horizontal_overflow": False, "trusted_audio_ended_ms": ended,
            "playback_order": ["three sample modes × 3", "U+17002 × 2", "U+17070 × 1",
                               "U+173CC × 1", "U+18D1F × 1", "ku A/D", "ŋ/g × 4",
                               "6077 × 2", "U+187F0 expansion × 3", "U+18D0F witness × 1",
                               "tense ABX × 3", "ŋ/g window ABX × 3", "U+18403 × 3",
                               "U+17D36 × 1","U+170D0 waist only × 1",
                               "U+173CD × 5","U+17B3D × 1","U+18166 × 1",
                               "pl:u aligned ŋ/g × 2","pl:u full n/d × 2","it:e counterexample ŋ/d × 2"],
            "unknown_grade_checked":"U+171E5", "abx_abstention":True,
            "silent_checked": ["U+18D20", "U+187F0"], "playable_filter": 6026, "recovered_filter":20, "reviewed_filter":19, "clauson_filter":54,
            "mp3_duration_s": seconds, "verse_tokens": 34, "audio_prefetch": False,
        }
    finally:
        browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=(ROOT / "index.html").as_uri())
    parser.add_argument("--out", type=Path, help="Write the JSON report here")
    parser.add_argument("--profile", action="append", choices=PROFILES)
    args = parser.parse_args()
    raw = (ROOT / "data/inventory.txt").read_bytes()
    codes = raw.decode("utf-8-sig").splitlines()
    probes = ["U+17FC9", "U+17023", "U+187F8", "U+18D09"]
    require(len(codes) == len(set(codes)) and set(probes) <= set(codes), "Invalid inventory")
    text = "".join(chr(int(code.removeprefix("U+"), 16)) for code in codes)
    samples = {r["code"] for r in json.loads((ROOT / "data/readings.json").read_text("utf-8"))}
    others = [code for code in codes if code not in samples]
    search_codes = list(dict.fromkeys(probes + [others[0], others[-1]]))
    report = {
        "utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "url": "file:index.html" if args.url.startswith("file:") else args.url,
        "host": f"{platform.system()} {platform.version()} {platform.machine()}",
        "playwright": version("playwright"), "inventory_size": len(codes),
        "inventory_sha256": sha256(raw).hexdigest(),
        "scope": ("CDP text layout, selection and in-page DataTransfer with keyboard insertion, "
                  "trusted HTML audio ended events. OS clipboard, IME, speaker, real mobile "
                  "devices and Safari not tested."),
        "profiles": {},
    }
    with sync_playwright() as pw:
        for name in args.profile or PROFILES:
            report["profiles"][name] = run(pw, name, args.url, text, search_codes)
    encoded = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(encoded, encoding="utf-8", newline="\n")
    else:
        print(encoded, end="")


if __name__ == "__main__":
    main()
