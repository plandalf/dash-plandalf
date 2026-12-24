# Plandalf for Dash

Setup guide with screenshots: https://plandalf.com/docs/frameworks/dash

Add a Buy button, inline Checkout or Deadline timer. Sellers need a [Plandalf account](https://plandalf.com). Free for your first $2k in sales.

## Start a new app

Use uv and Python 3.10 or later.

```sh
mkdir school && cd school
uv venv
. .venv/bin/activate
uv pip install "dash>=4,<5" https://github.com/plandalf/dash-plandalf/releases/download/v1.0.0/dash_plandalf-1.0.0-py3-none-any.whl
```

Create `app.py`. Replace YOUR-ORG and course with your shop and Checkout slug.

```python
from dash import Dash
from dash_plandalf import Settings, plandalf

shop = plandalf(Settings(host="YOUR-ORG.plandalf.dev", mode="test", everywhere=False))
app = Dash(__name__, plugins=[shop])
app.layout = shop.buy_button(link="course", label="Join now")

if __name__ == "__main__":
    app.run()
```

Run `python app.py` and open http://127.0.0.1:8050/. Register the shop once per app. Its inline head script watches for the first element, including after callbacks and page changes. Keep the closing head tag in custom index templates. Use `shop.inline_checkout(link="course")` or `shop.deadline_timer(timer="spring")` in layouts or callback results. Keep the inline component mounted while updating other outputs.

## Options

- Checkout link (`link`) accepts a slug or the final path segment of a pasted HTTP or HTTPS link. Button text (`label`) is required on Buy buttons.
- Opens as (`frame`) defaults to modal (Centred box). Other values are slideout (Panel from the side), bottom (Sheet from the bottom) and fullscreen (Full screen).
- Checkout size (`size`) accepts standard, compact, wide or fullscreen. Alignment (`align`) accepts left, center (Centre) or right. The first value is the default. CSS class (`css`) defaults to plandalf-buy. The starter style is used until you enter your own class.
- Timer slug (`timer`) is optional on a button and required for a Deadline timer. Deadline timers need your shop’s own Plandalf host. Shows as (`frame`) accepts inline (In the page, default), bar (Floating bar) or banner (Strip at the top of the page).
- Mode (`mode`) accepts live or test. Omit for the site default. **Add your site's address in Plandalf under Settings > Advanced > Test domains and connect a Stripe test account. Without both the checkout is live even when you choose Test.**

The host defaults to admin.plandalf.dev and must be a subdomain of plandalf.dev. The default mode is live. Visitors’ browsers load the async script `https://<host>/js/plandalf-sdk.js` once on pages with elements or on every page if enabled (off by default). No server requests to Plandalf or API keys are needed. See [content security policy](https://plandalf.com/docs/help/troubleshooting#csp).

## Removal

Stop the app, remove the package import, shop and plugins argument, and set `app.layout = html.Main("Course")` with `html` imported from dash. Run `uv pip uninstall dash-plandalf`, restart and clear cached pages.

Tested with Dash 4.5.2 on Python 3.11.15, 3.12.13 and 3.13.12. In the source checkout with the package installed run `python -m unittest discover tests`.

MIT · Plandalf · https://github.com/plandalf/dash-plandalf
