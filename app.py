import os
import random
import secrets
from flask import Flask, request, redirect, url_for

app = Flask(__name__)

WORDS = [
    "Pizza", "Hrad", "Ponorka", "Knihovna", "Sopka",
    "Letiště", "Kempování", "Zrcadlo", "Vlak", "Maják"
]

PLAYERS = ["Hráč 1", "Hráč 2", "Hráč 3", "Hráč 4"]

state = {
    "round": 0,
    "word": None,
    "imposter_index": None,
    "used_words": set(),
    "tokens": {},
    "player_urls": {}
}


def start_new_round():
    available = [w for w in WORDS if w not in state["used_words"]]
    if not available:
        state["used_words"].clear()
        available = WORDS.copy()

    chosen_word = random.choice(available)
    state["used_words"].add(chosen_word)

    tokens = {}
    player_urls = {}
    for i in range(len(PLAYERS)):
        token = secrets.token_urlsafe(8)
        tokens[token] = i
        player_urls[i] = token

    state["round"] += 1
    state["word"] = chosen_word
    state["imposter_index"] = random.randrange(len(PLAYERS))
    state["tokens"] = tokens
    state["player_urls"] = player_urls


start_new_round()


@app.route("/")
def index():
    return redirect(url_for("host"))


@app.route("/host", methods=["GET", "POST"])
def host():
    if request.method == "POST":
        start_new_round()
        return redirect(url_for("host"))

    items_html = []
    for i, name in enumerate(PLAYERS):
        token = state["player_urls"][i]
        full_url = url_for("player", token=token, _external=True)
        items_html.append(
            f'<li><strong>{name}:</strong> '
            f'<a href="/p/{token}">otevřít</a> — '
            f'<code>{full_url}</code></li>'
        )

    remaining = len(WORDS) - len(state["used_words"])
    return f"""
    <html>
    <head>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Imposter — Host</title>
    </head>
    <body style="font-family: sans-serif; padding: 20px; max-width: 720px; margin: auto;">
        <h2>Ovládání hry — Kolo #{state["round"]}</h2>
        <form method="post">
            <button type="submit" style="padding: 14px 24px; font-size: 18px; cursor: pointer;">
                Spustit nové kolo (nové odkazy)
            </button>
        </form>
        <h3>Odkazy pro toto kolo:</h3>
        <ul>{"".join(items_html)}</ul>
        <p><small>Zbývá nepoužitých slov v cyklu: {remaining}</small></p>
    </body>
    </html>
    """


@app.route("/p/<token>")
def player(token):
    player_id = state["tokens"].get(token)
    if player_id is None:
        return (
            "<h2>Odkaz je neplatný nebo už vypršel</h2>"
            "<p>Moderátor pravděpodobně spustil nové kolo.</p>",
            404,
        )

    is_imposter = (player_id == state["imposter_index"])
    role_text = "IMPOSTER" if is_imposter else state["word"]

    return f"""
    <html>
    <head>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Imposter — Kolo #{state["round"]}</title>
    </head>
    <body style="font-family: sans-serif; text-align: center; padding: 30px;">
        <p style="color: #666;">Kolo #{state["round"]} • {PLAYERS[player_id]}</p>
        <button id="toggleBtn" onclick="toggleWord()" style="padding: 16px 28px; font-size: 20px;">
            Ukázat mé slovo
        </button>
        <div id="secret" style="display: none; margin-top: 30px; font-size: 36px; font-weight: bold;">
            {role_text}
        </div>
        <script>
            function toggleWord() {{
                const el = document.getElementById("secret");
                const btn = document.getElementById("toggleBtn");
                if (el.style.display === "none") {{
                    el.style.display = "block";
                    btn.textContent = "Skrýt slovo";
                }} else {{
                    el.style.display = "none";
                    btn.textContent = "Ukázat mé slovo";
                }}
            }}
        </script>
    </body>
    </html>
    """


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False)
