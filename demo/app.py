import secrets

from dash import Dash, Input, Output, dcc, html
from editor import edit, password, read, slugs
from flask import Response, abort, redirect, render_template, request
from waitress import serve

from dash_plandalf import plandalf

app = Dash(__name__, title="Aperture School")
server = app.server
server.config["TRUSTED_HOSTS"] = ["127.0.0.1", "localhost"]
base = app.index_string


def configure():
    shop = plandalf(read("buy")[1])
    app.index_string = base
    shop.plug(app)


configure()
app.layout = html.Div(
    [
        dcc.Location(id="location", refresh=False),
        html.Main(id="page", style={"padding": "2em", "fontFamily": "system-ui"}),
    ]
)


@app.callback(Output("page", "children"), Input("location", "pathname"))
def draw(path):
    slug = (path or "/").strip("/") or "buy"
    if slug not in slugs:
        return "Page not found"
    data, config = read(slug)
    shop = plandalf(config)
    parts = [html.H1(data["title"]), html.P("Photography course · $249")]
    for key, element in [
        ("buy", shop.buy_button),
        ("inline", shop.inline_checkout),
        ("timer", shop.deadline_timer),
    ]:
        if data[key]:
            parts.append(element(**data[key]))
    if slug == "comment":
        parts.append(html.Span('<button data-plandalf-present="fake">'))
    return parts


@server.route("/editor", methods=["GET", "POST"])
@server.route("/editor/<slug>", methods=["GET", "POST"])
def editor(slug="buy"):
    auth = request.authorization
    if (
        not auth
        or auth.type != "basic"
        or auth.username != "admin"
        or not secrets.compare_digest(auth.password.encode(), password.read_bytes())
    ):
        return Response(status=401, headers={"WWW-Authenticate": "Basic"})
    if slug not in slugs:
        abort(404)
    if (
        request.method == "POST"
        and request.headers.get("Origin") != "http://127.0.0.1:19231"
    ):
        abort(403)
    ctx = edit(slug, request.form if request.method == "POST" else None)
    if ctx is None:
        configure()
        return redirect("/editor/" + slug, 303)
    return (
        render_template("edit.html", **ctx),
        422 if ctx["errors"] else 200,
        {"Cache-Control": "no-store"},
    )


serve(server, host="127.0.0.1", port=19231, threads=1)
