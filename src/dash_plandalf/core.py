"""Validation and presentation shared by the editor and public view."""

import re
from urllib.parse import urlsplit

NOTE = "For Test, add your site’s address in Plandalf under Settings > Advanced > Test domains and connect a Stripe test account. Without both the checkout is live even when you choose Test."
TIMER = "Deadline timers need your shop’s own host. Enter letters, numbers, underscores or hyphens."
OPEN = [
    ("modal", "Centred box"),
    ("slideout", "Panel from the side"),
    ("bottom", "Sheet from the bottom"),
    ("fullscreen", "Full screen"),
]
SHOW = [
    ("inline", "In the page"),
    ("bar", "Floating bar"),
    ("banner", "Strip at the top of the page"),
]
SIZE = [
    ("standard", "Standard"),
    ("compact", "Compact"),
    ("wide", "Wide"),
    ("fullscreen", "Full screen"),
]
ALIGN = [("left", "Left"), ("center", "Centre"), ("right", "Right")]
MODE = [("", "Site default"), ("live", "Live"), ("test", "Test")]
KINDS = [
    ("buy", "Plandalf Buy button (open a Checkout)"),
    ("inline", "Plandalf inline Checkout (pay on this page)"),
    ("timer", "Plandalf Deadline timer (show time remaining)"),
]


def settings_for(config):
    config = {k: v for k, v in (config or {}).items() if v is not None}
    host = config.get("host", "admin.plandalf.dev")
    if (
        not isinstance(host, str)
        or len(host) > 253
        or not re.fullmatch(
            r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+plandalf\.dev",
            host,
            re.IGNORECASE | re.ASCII,
        )
    ):
        raise ValueError(
            "Invalid Plandalf host. Enter admin.plandalf.dev or your shop subdomain of plandalf.dev without a scheme or path."
        )
    mode = config.get("mode", "live")
    if mode not in ("live", "test"):
        raise ValueError("Invalid Plandalf Mode. Enter live or test.")
    if type(config.get("everywhere", False)) is not bool:
        raise ValueError("Invalid Load on every page. Enter True or False.")
    return host, mode


def slug(value, link=False):
    value = value.replace("&nbsp;", " ").strip() if isinstance(value, str) else ""
    if link and value.lower().startswith(("https://", "http://")):
        try:
            url = urlsplit(value)
            if (
                url.username is not None
                or not url.hostname
                or url.port == 0
                or re.search(r"\s", value)
            ):
                return ""
            value = url.path.rstrip("/").split("/")[-1]
        except ValueError:
            return ""
    return value if re.fullmatch("[A-Za-z0-9_-]+", value) else ""


LINK = "Paste a Checkout link or enter its slug. Leave it empty to show nothing."
CSS = "The starter style is used until you enter your own class."
LABEL_ERROR = "Missing Button text. Enter Buy now or another label."
LINK_ERROR = "Invalid Checkout link. Paste a link or enter a slug like spring-sale."
TIMER_ERROR = "Invalid Timer slug. Enter a slug like spring-sale."
STARTER = "background:#12645e;color:#fff;font:inherit;font-weight:600;border:0;border-radius:4px;padding:.7em 1.2em"
