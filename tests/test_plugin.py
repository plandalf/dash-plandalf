import unittest

from dash_plandalf import BuyButton, DeadlineTimer, InlineCheckout, Settings


class Options(unittest.TestCase):
    def test_invalid(self):
        for host in [
            "plandalf.dev",
            "-a.plandalf.dev",
            "x.plandalf.dev.evil",
            "x.plandalf.dev/",
            "<x>.plandalf.dev",
        ]:
            with self.assertRaisesRegex(ValueError, "host"):
                Settings(host=host)
        for link in [
            "",
            None,
            "javascript:foo",
            "https://x/",
            "a b",
            "https://user@evil/ok",
            "<svg>",
        ]:
            with self.assertRaisesRegex(ValueError, "Checkout link"):
                InlineCheckout(link=link)
        for opts in [
            {"size": "full"},
            {"frame": "evil"},
            {"align": "abc"},
            {"timer": "<tag>"},
            {"mode": "foo"},
        ]:
            with self.assertRaises(ValueError):
                BuyButton(link="x", label="Join", **opts)
        with self.assertRaisesRegex(ValueError, "Button text"):
            BuyButton(link="x", label=" ")
        with self.assertRaisesRegex(ValueError, "Timer slug"):
            DeadlineTimer(timer="https://x/y")

    def test_defaults(self):
        self.assertEqual(Settings(mode=None, host=None, everywhere=None), Settings())
        self.assertEqual(
            InlineCheckout(link=" &nbsp;https://example.org/c/slug-1_/?x#y ").link,
            "slug-1_",
        )


class Components(unittest.TestCase):
    def test_app(self):
        from dash import Dash, html

        from dash_plandalf import plandalf

        shop = plandalf()
        app = Dash(__name__, plugins=[shop])
        app.layout = html.Main(
            [
                shop.buy_button(link="a", label="<svg>", timer="x", css="custom"),
                shop.inline_checkout(link="a"),
                shop.deadline_timer(timer="x"),
            ]
        )
        self.assertEqual(app.index_string.count("plandalf-sdk.js"), 1)
        self.assertNotIn("plandalf-sdk.js", Dash(__name__).index_string)
        with self.assertRaisesRegex(ValueError, "one Plandalf"):
            shop.plug(app)
        button, mount, timer = app.layout.children
        self.assertEqual(getattr(button.children, "data-plandalf-apply-promo"), "x")
        self.assertNotIn("background", button.children.style)
        self.assertIsNone(mount.children)
        self.assertEqual(getattr(timer, "data-plandalf-frame"), "inline")
        with self.assertRaisesRegex(ValueError, "BuyButton"):
            shop.buy_button(label="Buy")
