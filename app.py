import os
import random
import secrets
from pathlib import Path
from flask import Flask, request, redirect, url_for

app = Flask(__name__)

DEFAULT_WORDS = [
"absolutní nula", "absurdní drama", "Achillova pata", "akvarijní rybka", "americký sen", "Amorův šíp", "anabolický steroid", "anděl strážný", "antistresový míček", "antiseptický klouzek", "argumentační faul", "Ariadnina nit", "aritmetický průměr", "atletická postava", "atomový hřib", "Augiášův chlév", "babí léto", "Babylonská věž", "banánová republika", "básnické střevo", "běžecké lyžování", "běžící pás", "Bermudský trojúhelník", "bezhlavý jezdec", "bezpáteřní člověk", "betonová zahrada", "bicí nástroj", "bílá paní", "bílá vrána", "bílé krvinky", "bílé místo", "bílý kůň", "biologická zbraň", "Blaničtí rytíři", "blbá nálada", "bludný Holanďan", "bludný kořen", "bobr evropský", "bod zlomu", "boží dopuštění", "boží mlýny", "boží muka", "bramborová medaile", "braní mimochodem", "cukr moučka", "černá díra", "černá hodinka", "černá kronika", "černá ovce", "černá vdova", "Černý pátek", "černý Petr", "černý humor", "černý kůň", "černý pasažér", "červená knihovna", "červený koberec", "cestovní horečka", "cestovní ruch", "chlupatá deka", "chodící encyklopedie", "chyba lávky", "čistá postupka", "čistokrevné plemeno", "čistý štít", "dálkové studium", "Damoklův meč", "Danajský dar", "daňový ráj", "darovaný kůň", "davové šílenství", "dávivý reflex", "dechberoucí výkon", "definice kruhem", "dělba práce", "dělnická třída", "Den blbec", "den D", "dentální nit", "desatero přikázání", "despotický otec", "deštný prales", "digitální stopa", "diplomová práce", "dívčí války", "divadelní představení", "dlažební kostka", "dlouhá chvíle", "dobrá vůle", "dobré bydlo", "dominový efekt", "domov důchodců", "domovní prohlídka", "domovní znamení", "dopravní kužel", "dopravní nehoda", "dopravní přestupek", "dršťková polévka", "dvojčata hadr", "dvojí metr", "dvouletá rostlina", "efekt přihlížejícího", "epileptický záchvat", "eskalace konfliktu", "externí disk", "faraonova pomsta", "fata morgána", "fekální vůz", "finská sauna", "firemní večírek", "fiskální politika", "flanelová košile", "francouzské hole", "generální úklid", "genetické inženýrství", "globální měřítko", "globální oteplování", "gumový medvídek", "hasicí přístroj", "heraldický symbol", "herkulovský úkol", "hlava pomazaná", "hlava rodiny", "hlava skopová", "hloupý Honza", "hlubinný ponor", "hodina H", "hodinový manžel", "holé neštěstí", "horká jehla", "horká linka", "horký brambor", "hořká pilulka", "hraběnčiny řezy", "hrdelní trest", "hromádka neštěstí", "hrstka statečných", "hřib satan", "hvězdná pěchota", "hybatel dějin", "chemický průmysl", "infarkt myokardu", "italská domácnost", "jablko sváru", "jaderná havárie", "jádro pudla", "jarní deprese", "javorový sirup", "jeskynní malba", "jestřábí oko", "ježura australská", "jiskra naděje", "jízdní řád", "Jobova zvěst", "kachní žaludek", "kafkovský hrdina", "kámen mudrců", "kámen úrazu", "kandované ovoce", "káně velké", "kesonová nemoc", "koaliční partner", "koláčový graf", "kolektivní paměť", "koloběh života", "kolo štěstí", "Kolumbovo vejce", "komplex méněcennosti", "konečná stanice", "konečné řešení", "konzumní společnost", "kostní dřeň", "kouzelná flétna", "kouzelná hůlka", "kouzelnický trik", "kouzelný dědeček", "kovářova kobyla", "krabicové víno", "král zvířat", "královská hostina", "krevní obraz", "krevní sraženina", "krok stranou", "kruhový objezd", "kruhový trénink", "krycí jméno", "křišťálová koule", "křížový výslech", "kukaččí vejce", "kukuřičné pole", "kulečníková koule", "kulový blesk", "kůň Převalského", "kupní smlouva", "kuří oko", "kvantový počítač", "kvadratická rovnice", "kyvadlová doprava", "labutí píseň", "lakonická odpověď", "ledvinové kameny", "leklá ryba", "lesní ovoce", "lesní školka", "letní kino", "letecká katastrofa", "letecký dispečer", "liga mistrů", "liška podšitá", "lidová píseň", "lví podíl", "magisterský titul", "Malý vůz", "manželská krize", "manžetový knoflík", "marná snaha", "matematická analýza", "medvědí česnek", "medvědí služba", "menstruační cyklus", "mezilidské vztahy", "mezilopatkové svaly", "mexická vlna", "milosrdná lež", "míra inflace", "mistr tesař", "mistrovské dílo", "modrá krev", "mokrý sen", "molární hmotnost", "módní výstřelek", "moudrá sova", "mravenčí práce", "Mrtvé moře", "mrtvý policajt", "mrtvý úhel", "Murphyho zákon", "muž činu", "náboženská sekta", "náboženský fanatik", "nadzvuková rychlost", "náhlá smrt", "náhodná veličina", "náhorní plošina", "nájemný vrah", "nakládaný hermelín", "napoleonský komplex", "navoskovaná lyže", "neplánované těhotenství", "nervová soustava", "nesouvislá věta", "nešťastná láska", "nevěřící Tomáš", "nigerijský dopis", "noční stolek", "noční tramvaj", "nouzový východ", "novinářská kachna", "obětní beránek", "objevení Ameriky", "občanská společnost", "období vzdoru", "obložený chlebíček", "Occamova břitva", "ocelová pěst", "odpadní jímka", "oidipovský komplex", "okenní římsa", "okno dokořán", "okurková sezóna", "onkologické onemocnění", "operní diva", "opičí láska", "organizovaný chaos", "orná půda", "oslí můstek", "ostré lokty", "otevřená náruč", "otevřená rána", "otevřené moře", "otevřený problém", "ovesná kaše", "ovesné vločky", "padlý anděl", "palčivá otázka", "paliativní péče", "Pandořina skříňka", "panenka skákavá", "panoramatický snímek", "pardubický perník", "patentní úřad", "patová situace", "pátá kolona", "penzijní připojištění", "perličková koupel", "perníková chaloupka", "perský koberec", "pěstní souboj", "pivní pupek", "pionýrský tábor", "placebo efekt", "platónská láska", "poštovní tajemství", "podaná rukavice", "podnikatelské baroko", "pohár trpělivosti", "polibek smrti", "policejní radar", "politická mapa", "pomocný kuchař", "porucha osobnosti", "poslední mohykán", "poslední slovo", "poslední večeře", "posmrtný život", "postřelená husa", "poštovní holub", "poštovní známka", "Potěmkinova vesnice", "potrefená husa", "pouliční osvětlení", "prasečí chřipka", "prasečí valčík", "pracovní pohovor", "pracovní pochůzky", "pracovní neschopnost", "právní vakuum", "presumpce neviny", "produktivita práce", "prostorová představivost", "předoperační vyšetření", "předžalobní výzva", "přerušovaný styk", "přespolní běh", "přesýpací hodiny", "příčina úmrtí", "příčná flétna", "příčný práh", "příruční zavazadlo", "prvočíselný rozklad", "psí kusy", "psí plemeno", "pták ohnivák", "pyramidové schéma", "rajská zahrada", "rajský plyn", "rajčatový protlak", "raketový sport", "ranní ptáče", "realitní makléř", "relativní četnost", "rizikové těhotenství", "rodinná hrobka", "rodinné stříbro", "rodičovský příspěvek", "Rubikova kostka", "ruční práce", "ruská ruleta", "růžové brýle", "rýsovací pomůcky", "řadicí páka", "řetězová reakce", "řetězový e-mail", "říční tok", "salátová mísa", "samá voda", "sedmé nebe", "sedmihlavá saň", "segedínský guláš", "selektivní sluch", "sexuální deviant", "siamská dvojčata", "silná osobnost", "sisyfovská práce", "skleníkový efekt", "skleněné dítě", "skrytý význam", "sladká pomsta", "sladké mámení", "slaměný panák", "slepá mapa", "slepá ulice", "slepecká hůl", "slepý náboj", "slovní spojení", "směrodatná odchylka", "smíšená bojová umění", "smíšené pocity", "sněhový jazyk", "sněžná slepota",  "sociální interakce", "sociální síť", "solární panel", "soudní spor", "soukromé vlastnictví", "sprchový kout", "srdcová sedma", "srdeční vada", "stará bačkora", "stará škola", "starý mládenec", "starý pardál", "státní převrat", "státní rozpočet", "stěhovavý pták", "stínové divadlo", "stínová vláda", "století páry", "stockholmský syndrom", "stříbrné plátno", "studená sprcha", "studený čumák", "studnice vědomostí", "svatební oznámení", "svatý grál", "svědkové Jehovovi", "světelná signalizace", "syndrom vyhoření", "Šalamounovo hovno", "šavlozubý tygr", "šedá eminence", "šermířský souboj", "šindelová střecha", "šlechetné gesto", "španělská vesnice", "španělský ptáček", "špinavé peníze", "štafetový kolík", "štěchovický poklad", "švýcarské hodinky", "tah na branku", "Tantalova muka", "Tasmánský čert", "tavná pistole", "tažný pták", "technická vymoženost", "technické kreslení", "tenisový loket", "teorie grup", "teorie relativity", "teroristický útok", "těžká váha", "Thorovo kladivo", "tichá domácnost", "tichá pošta", "tichá voda", "tiché víno", "tichý zabiják", "tikající bomba", "tiskařský šotek", "tlusté sklo", "točená zmrzlina", "trezorový film", "Třetí říše", "třídní boj", "třídní kniha", "trojský kůň", "turecké vejce", "ucho Jidášovo", "učitel národa", "uherský rok", "umělá inteligence", "úhel pohledu", "ústavní puč", "vačková hřídel", "válečná sekera", "vánoční besídka", "vánoční cukroví", "Varolův most", "věcné břemeno", "věčný student", "vektorový součin", "veřejné mínění", "Velká medvědice", "velký bratr", "vesnická zábava", "většinový názor", "vietnamská restaurace", "virtuální realita", "vodní dělo", "vodní kámen", "vodní slalom", "volání divočiny", "volební právo", "volské oko", "vřetenní kost", "vrtěti psem", "výherní strategie", "vyjmenované slovo", "vykřičený dům", "vysoká zvěř", "vystřelené oko", "výšková budova", "vzdušné zámky", "žabomyší války", "začarovaný kruh", "záchodová mísa", "zákaz vjezdu", "zakázané ovoce", "zakopaný pes", "zákon schválnosti", "zástupný problém", "zemní plyn", "země zaslíbená", "zimní radovánky", "zlatá cihla", "zlatá mládež ", "zlaté dno", "zlaté jablko", "zlaté prasátko", "zlatý déšť", "zlatý důl", "zlatý padák", "znamení zvěrokruhu", "zorný úhel", "zpáteční lístek", "zpětné zrcátko", "zrnko pravdy", "ztráta času", "zub moudrosti", "zubní kaz", "zvonky štěstí", "žaludeční vřed", "železná lady", "železná košile", "železniční přejezd", "železniční vlečka", "židovská víra", "životní prostředí", "životní pouť", "žravá dáma", "žvýkací tabák"   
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
