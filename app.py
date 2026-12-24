import os
import random
import secrets
from pathlib import Path
from flask import Flask, request, redirect, url_for

app = Flask(__name__)

DEFAULT_WORDS = [
    "skleněné dítě", "mrtvý úhel", "vlaková souprava",
    "svařák na trzích", "jízda lanovkou", "noční vlak",
    "půlnoční koupání", "ledová tříšť", "studený čumák",
    "slepá ulička", "tichá domácnost", "zlatý důl",
]

ROLE_POOL = ["VĚRNÝ", "VĚRNÝ", "VĚRNÝ", "VĚRNÝ", "ZRÁDCE"]


def load_words():
    words_file = Path(__file__).resolve().parent / "slova.txt"
    if words_file.exists():
        lines = [
            line.strip()
            for line in words_file.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        if lines:
            return lines
    return DEFAULT_WORDS.copy()


WORDS = load_words()
PLAYERS = ["Oliver", "Ema", "Alžběta", "Gregor"]

state = {
    "round": 0,
    "word": None,
    "roles": {},
    "used_words": set(),
    "tokens": {},
    "player_urls": {},
}


def draw_roles_for_players(player_count):
    if player_count <= len(ROLE_POOL):
        return random.sample(ROLE_POOL, k=player_count)
    # Pojistka, kdybyste někdy přidal víc než 5 hráčů
    pool = list(ROLE_POOL)
    while len(pool) < player_count:
        pool.append("VĚRNÝ")
    random.shuffle(pool)
    return pool[:player_count]


def start_new_round():
    global WORDS
    if not WORDS:
        WORDS = load_words()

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

    drawn_roles = draw_roles_for_players(len(PLAYERS))
    roles = {i: drawn_roles[i] for i in range(len(PLAYERS))}

    state["round"] += 1
    state["word"] = chosen_word
    state["roles"] = roles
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
        <p><small>Zbývá nepoužitých slov v cyklu: {remaining} (celkem {len(WORDS)})</small></p>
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

    role = state["roles"].get(player_id, "VĚRNÝ")
    role_text = "ZRÁDCE" if role == "ZRÁDCE" else state["word"]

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
