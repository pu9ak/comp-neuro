import sys, re, collections
from playwright.sync_api import sync_playwright
G = sys.argv[1]; LS = sys.argv[2:]; path = f"/home/claude/site/guide-{G}.html"; url = f"file://{path}"
s = open(path).read(); ids = re.findall(r'\sid="([^"]+)"', s)
print("duplicate ids:", [k for k, v in collections.Counter(ids).items() if v > 1][:5])
with sync_playwright() as p:
    b = p.chromium.launch()
    for scheme in ["light", "dark"]:
        pg = b.new_page(viewport={"width": 1280, "height": 1000}, color_scheme=scheme); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" and "ERR_TUNNEL" not in m.text else None)
        pg.goto(url + "#start"); pg.wait_for_timeout(500)
        for v in ["glossary"] + [f"pass1-l{L}" for L in LS] + ["pass2", "verification"]:
            pg.goto(f"{url}#{v}"); pg.wait_for_timeout(150)
            on = pg.evaluate("document.querySelector('.view.on').id")
            if scheme == "light":
                print(v, "on" if on == v else "NOT ON", "cards", pg.locator(f"#{v} article.card").count(), "figs", pg.locator(f"#{v} figure.fig").count(), "words", pg.locator(f"#{v} .words").count())
        print(scheme, "errors:", errs)
        if scheme == "light":
            for L in LS:
                pg.goto(f"{url}#pass1-l{L}"); pg.wait_for_timeout(200)
                pg.locator(f"#pass1-l{L} .orient").screenshot(path=f"/home/claude/work/g{G}-o{L}.png")
    b.close()
