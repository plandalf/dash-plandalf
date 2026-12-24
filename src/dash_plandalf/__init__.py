from typing import Literal

from dash import html
from pydantic import BaseModel, ConfigDict, StrictBool, field_validator

from . import core


class Options(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        str_strip_whitespace=True,
        revalidate_instances="always",
    )

    @field_validator("*", mode="before")
    @classmethod
    def defaults(cls, value, info):
        field = cls.model_fields[info.field_name]
        if value is None and not field.is_required():
            return field.default
        return value


class Settings(Options):
    host: str = "admin.plandalf.dev"
    mode: Literal["live", "test"] = "live"
    everywhere: StrictBool = False

    @field_validator("host")
    @classmethod
    def host_name(cls, value: str) -> str:
        return core.settings_for({"host": value})[0]


class InlineCheckout(Options):
    link: str
    mode: Literal["", "test", "live"] = ""

    @field_validator("link", mode="before")
    @classmethod
    def checkout_link(cls, value) -> str:
        link = core.slug(value, True)
        if not link:
            raise ValueError(core.LINK_ERROR)
        return link


class BuyButton(InlineCheckout):
    label: str
    frame: Literal["modal", "slideout", "bottom", "fullscreen"] = "modal"
    size: Literal["standard", "compact", "wide", "fullscreen"] = "standard"
    timer: str = ""
    align: Literal["left", "center", "right"] = "left"
    css: str = "plandalf-buy"

    @field_validator("label", mode="before")
    @classmethod
    def button_text(cls, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(core.LABEL_ERROR)
        return value

    @field_validator("timer")
    @classmethod
    def optional_timer(cls, value):
        if value and not core.slug(value):
            raise ValueError(core.TIMER_ERROR)
        return value


class DeadlineTimer(Options):
    timer: str
    frame: Literal["inline", "bar", "banner"] = "inline"

    @field_validator("timer", mode="before")
    @classmethod
    def timer_slug(cls, value):
        timer = core.slug(value)
        if not timer:
            raise ValueError(core.TIMER_ERROR)
        return timer


class plandalf:
    """An app-scoped Dash plugin and component factory."""

    def __init__(self, settings=None):
        self.shop = Settings.model_validate(settings if settings is not None else {})

    def plug(self, app):
        """Insert the loader once, before Dash mounts its layout."""
        if 'id="dash-plandalf"' in app.index_string:
            raise ValueError("Register one Plandalf plugin per Dash app.")
        loader = f"""<script id="dash-plandalf">
(() => {{
  const src = "https://{self.shop.host}/js/plandalf-sdk.js";
  const observer = new MutationObserver(load);
  function load() {{
    if (!{str(self.shop.everywhere).lower()} &&
        !document.querySelector('[data-plandalf-present],[data-plandalf-mount],[data-plandalf-promo]')) return;
    observer.disconnect();
    if (document.querySelector('script[src="' + src + '"]')) return;
    const sdk = document.createElement("script");
    sdk.async = true;
    sdk.src = src;
    document.head.appendChild(sdk);
  }}
  observer.observe(document.documentElement, {{subtree:true,childList:true}});
  load();
}})();
</script>"""
        if "</head>" not in app.index_string:
            raise ValueError("Add </head> to the Dash index template for Plandalf.")
        app.index_string = app.index_string.replace("</head>", loader + "</head>", 1)

    def buy_button(self, **options):
        """Open a Plandalf Checkout from a button."""
        b = BuyButton.model_validate(options)
        css = b.css or "plandalf-buy"
        style = {"float": "none", "width": "auto"}
        if css == "plandalf-buy":
            style.update(
                background="#12645e",
                color="#fff",
                font="inherit",
                fontWeight=600,
                border=0,
                borderRadius="4px",
                padding=".7em 1.2em",
            )
        attrs = {
            "data-plandalf-present": b.link,
            "data-plandalf-mode": b.mode or self.shop.mode,
            "data-plandalf-frame": b.frame,
            "data-plandalf-size": b.size,
        }
        if b.timer:
            attrs["data-plandalf-apply-promo"] = b.timer
        button = html.Button(
            b.label,
            type="button",
            className=css,
            style=style,
            disable_n_clicks=True,
            **attrs,
        )
        return html.Div(
            button,
            style={"margin": "1em 0", "textAlign": b.align},
            key="button:" + b.model_dump_json(),
        )

    def inline_checkout(self, **options):
        """Mount a Plandalf Checkout in an empty React leaf."""
        b = InlineCheckout.model_validate(options)
        mode = b.mode or self.shop.mode
        return html.Div(
            key=f"checkout:{b.link}:{mode}",
            style={"margin": "1em 0", "isolation": "isolate", "width": "100%"},
            **{"data-plandalf-mount": b.link, "data-plandalf-mode": mode},
        )

    def deadline_timer(self, **options):
        """Show a Plandalf Deadline timer."""
        b = DeadlineTimer.model_validate(options)
        return html.Div(
            key=f"timer:{b.timer}:{b.frame}",
            **{"data-plandalf-promo": b.timer, "data-plandalf-frame": b.frame},
        )
