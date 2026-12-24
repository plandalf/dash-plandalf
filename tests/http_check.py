"""Exercise the installed demo, including a save and restore on the plain page."""

import sqlite3
import sys
from pathlib import Path

import httpx
from bs4 import BeautifulSoup

root = Path(".sandbox")
phase = sys.argv[1]
base = "http://127.0.0.1:19231"
c = httpx.Client(base_url=base, trust_env=False, timeout=35)


def parse(response, status=200):
    assert response.status_code == status, response.status_code
    doc = BeautifulSoup(response.text, "html5lib")
    assert str(BeautifulSoup(str(doc), "html5lib")) == str(doc)
    if not response.request.url.path.startswith("/editor"):
        import subprocess

        assert bool(doc.select_one("#dash-plandalf")) == (phase != "removed")
        rendered = subprocess.check_output(
            ["node", "tests/render.cjs", response.request.url.path],
            text=True,
            timeout=8,
        )
        doc = BeautifulSoup(rendered, "html5lib")
        assert str(BeautifulSoup(str(doc), "html5lib")) == str(doc)
        (root / f"{phase}-{response.request.url.path[1:]}.dom.html").write_text(
            rendered
        )
    return doc


def public():
    for name, attr in [
        ("buy", "present"),
        ("timer", "promo"),
        ("inline", "mount"),
        ("plain", ""),
        ("comment", ""),
    ]:
        res = c.get("/" + name)
        doc = parse(res)
        (root / f"{phase}-{name}.html").write_text(res.text)
        assert (
            doc.h1.text == "Aperture School"
            and doc.p.text == "Photography course · $249"
        )
        placed = attr and phase != "removed"
        assert len(
            doc.select(
                "[data-plandalf-present],[data-plandalf-mount],[data-plandalf-promo]"
            )
        ) == int(bool(placed))
        assert len(doc.select("script[src]")) == int(bool(placed))
        if placed:
            assert doc.select_one(f"[data-plandalf-{attr}]")[
                f"data-plandalf-{attr}"
            ] == (
                "spring" if attr == "promo" else "photography-course-bundle-ZJqYbR5lP36"
            )
            assert (
                doc.script.has_attr("async")
                and doc.script["src"]
                == "https://webflow-review-studio.plandalf.dev/js/plandalf-sdk.js"
            )
        if name == "comment":
            assert "fake" in doc.get_text()


public()
if phase == "removed":
    print("removed five routes OK")
    sys.exit()
url = "/editor"
r = c.get(url)
assert r.status_code == 401 and r.headers["www-authenticate"] == "Basic"
c.auth = ("admin", (root / "admin.private").read_text())
url = "/editor/plain"
for slug in ["buy", "inline", "timer", "comment", "plain"]:
    doc = parse(c.get("/editor/" + slug))
    assert len(doc.select("fieldset")) == 4 and doc.select_one('a[href="#settings"]')
    assert "Test domains" in doc.text and "shop’s own" in doc.text
    assert all(
        doc.find(attrs={"name": key})
        for key in ["buy_link", "buy_label", "inline_link", "timer_timer"]
    )
assert c.post(url, headers={"origin": "https://invalid.example"}).status_code == 403
defaults = {
    "title": "Aperture School",
    "host": "webflow-review-studio.plandalf.dev",
    "mode": "test",
    "buy_link": "",
    "buy_label": "Join now",
    "buy_frame": "modal",
    "buy_align": "left",
    "buy_size": "standard",
    "buy_mode": "",
    "buy_css": "plandalf-buy",
    "buy_timer": "",
    "inline_link": "",
    "inline_mode": "",
    "timer_timer": "",
    "timer_frame": "inline",
}


def save(error=None, **changes):
    data = {**defaults, **changes}
    response = c.post(url, data=data, headers={"origin": base})
    if error:
        doc = parse(response, 422)
        for selector in [
            "header",
            "title",
            "h1",
            "[role=alert]",
            "[aria-invalid=true]",
        ]:
            assert len(doc.select(selector)) == 1
        control = doc.select_one("[aria-invalid=true]")
        assert control["name"] == error and control.parent.find(attrs={"role": "alert"})
        assert doc.select_one("#title")["value"] == data["title"]
        assert doc.select_one("#inline_link")["value"] == data["inline_link"]
        assert doc.select_one("#buy_label")["value"] == data["buy_label"]
    else:
        assert response.status_code == 303, response.status_code


def row():
    with sqlite3.connect(root / "school/school.sqlite") as db:
        return db.execute(
            "SELECT title,buy,inline,timer FROM pages WHERE slug='plain'"
        ).fetchone()


save(title="New title")
assert row() == ("New title", None, None, None)
for key, bad in [
    ("host", "bad.invalid"),
    ("buy_link", "javascript:x"),
    ("buy_label", ""),
    ("timer_timer", "<svg>"),
    ("inline_link", "https://bad/"),
]:
    save(
        key,
        **{
            "title": "Keep this",
            "buy_link": "x",
            "buy_label": "Stay",
            "inline_link": "abc",
            key: bad,
        },
    )
    assert row()[0] == "New title"
save(
    host="example.plandalf.dev",
    mode="live",
    buy_link="https://x/o/test-1?x=2",
    buy_label="<svg>",
    buy_css='x" onclick="evil',
    inline_link="abc",
    timer_timer="spring",
    timer_frame="bar",
)
doc = parse(c.get("/plain"))
assert (
    len(doc.select("script")) == 1
    and doc.script["src"] == "https://example.plandalf.dev/js/plandalf-sdk.js"
)
assert doc.button.text == "<svg>" and not doc.svg and not doc.button.has_attr("onclick")
assert (
    doc.button["data-plandalf-present"] == "test-1"
    and doc.button["data-plandalf-mode"] == "live"
)
assert doc.select_one('[data-plandalf-frame="bar"]')
save(title="Changed", buy_link="", inline_link="keep")
assert row()[0] == "Changed" and row()[1] is None and row()[2]
doc = parse(c.get("/plain"))
assert not doc.button and doc.select_one('[data-plandalf-mount="keep"]')
save(everywhere="on")
assert parse(c.get("/plain")).script
save()
public()
print(phase, "five routes, five edit screens, auth, origin, validation, persistence OK")
