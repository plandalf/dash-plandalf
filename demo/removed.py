from dash import Dash, Input, Output, dcc, html
from waitress import serve

app = Dash(__name__)
app.layout = html.Div(
    [dcc.Location(id="location", refresh=False), html.Main(id="page")]
)


@app.callback(Output("page", "children"), Input("location", "pathname"))
def draw(path):
    return [
        html.H1("Aperture School"),
        html.P("Photography course · $249"),
        html.Span("fake" if path == "/comment" else ""),
    ]


serve(app.server, host="127.0.0.1", port=19231)
