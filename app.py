import streamlit as st
import pandas as pd
import requests
import re
import time

st.set_page_config(
    page_title="EDH Deck Builder",
    page_icon="⚔️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Session state ──────────────────────────────────────────────────────────────
if "commander_chosen" not in st.session_state:
    st.session_state["commander_chosen"] = ""

# ── CSS ────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@300;400;600;700;800;900&display=swap');

:root {
    --bg:          #080808;
    --bg-card:     #121212;
    --bg-panel:    #0e0e0e;
    --border:      #242424;
    --border-hi:   #383838;
    --text:        #f2f2f2;
    --text-muted:  #909090;
    --text-dim:    #555555;
    --grad-a:      #e86a2a;   /* orange */
    --grad-b:      #2ad4c8;   /* teal   */
    --grad-c:      #8b5cf6;   /* violet */
    --owned-bg:    #091a12;
    --owned-bdr:   #1a5c38;
    --owned-glow:  rgba(26,92,56,0.25);
    --miss-bg:     #150808;
    --miss-bdr:    #6b2020;
    --miss-glow:   rgba(107,32,32,0.2);
    --chip-bg:     #1e1e1e;
    --chip-text:   #d8d8d8;
    --own-tag-bg:  #1a5c38;
    --own-tag-txt: #7effc4;
    --mis-tag-bg:  #6b2020;
    --mis-tag-txt: #ffb3b3;
    --type-bg:     #161616;
    --type-txt:    #c0c0c0;
}

html, body, [class*="css"] {
    font-family: 'Manrope', sans-serif;
    background: var(--bg) !important;
    color: var(--text);
}
.main  { background: var(--bg) !important; }
.block-container { background: var(--bg) !important; padding-top: 0 !important; max-width:100% !important; }
section[data-testid="stMain"] { background: var(--bg) !important; }

h1,h2,h3 { font-family:'Manrope',sans-serif !important; color: var(--text) !important; }

/* ─────────────────────────────────────────
   HERO HEADER  — full-width gradient mesh
   like the "UNLOCKING BOUNDLESS" slide
───────────────────────────────────────── */
.app-header {
    position: relative;
    overflow: hidden;
    padding: 3.5rem 3rem 2.8rem;
    margin-bottom: 0;
    background: var(--bg);
    border-bottom: 1px solid var(--border);
}
/* gradient orbs */
.app-header::before {
    content: '';
    position: absolute; inset: 0;
    background:
        radial-gradient(ellipse 55% 80% at 80% 20%, rgba(232,106,42,0.28) 0%, transparent 60%),
        radial-gradient(ellipse 45% 60% at 15% 80%, rgba(42,212,200,0.2)  0%, transparent 55%),
        radial-gradient(ellipse 40% 50% at 55% 55%, rgba(139,92,246,0.15) 0%, transparent 50%);
    pointer-events: none;
}
.app-header-inner { position: relative; z-index:1; }
.app-header h1 {
    font-size: clamp(2rem, 4vw, 3.4rem);
    font-weight: 900;
    letter-spacing: -0.02em;
    line-height: 1.05;
    margin: 0 0 0.5rem;
    text-transform: uppercase;
}
/* italic accent word — teal like the reference "AGENTIC" */
.app-header h1 em {
    font-style: italic;
    background: linear-gradient(90deg, var(--grad-b), var(--grad-a));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.app-header p {
    color: var(--text-muted);
    font-size: 0.9rem;
    font-weight: 500;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin: 0;
}

/* ─────────────────────────────────────────
   CARD ROWS
───────────────────────────────────────── */
.card-row {
    display: flex;
    align-items: center;
    gap: 0.65rem;
    padding: 0.5rem 0.85rem;
    margin-bottom: 0.25rem;
    border-radius: 5px;
    border: 1px solid var(--border);
    background: var(--bg-card);
    transition: border-color 0.12s, background 0.12s;
}
.card-row:hover { border-color: var(--border-hi); background: #161616; }
.card-row.owned {
    background: var(--owned-bg);
    border-color: var(--owned-bdr);
    box-shadow: inset 3px 0 0 var(--owned-bdr);
}
.card-row.missing {
    background: var(--miss-bg);
    border-color: var(--miss-bdr);
    box-shadow: inset 3px 0 0 var(--miss-bdr);
}

.card-name {
    flex: 1;
    font-size: 0.875rem;
    font-weight: 600;
    color: var(--text);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    cursor: default;
    letter-spacing: 0.01em;
}

/* ── Badges ── */
.badge {
    font-size: 0.58rem;
    font-weight: 800;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    padding: 0.1rem 0.42rem;
    border-radius: 3px;
    white-space: nowrap;
    flex-shrink: 0;
}
.badge-owned   { background: var(--own-tag-bg); color: var(--own-tag-txt); }
.badge-missing { background: var(--mis-tag-bg); color: var(--mis-tag-txt); }

/* ── Synergy bar ── */
.bar-wrap { width:60px; min-width:60px; height:3px; background:#2a2a2a; border-radius:2px; }
.bar-fill {
    height:3px; border-radius:2px;
    background: linear-gradient(90deg, var(--grad-b), var(--grad-a));
}

/* ── Chips ── */
.chip {
    font-size: 0.68rem; font-weight:700;
    background: var(--chip-bg); color: var(--chip-text);
    padding: 0.1rem 0.38rem; border-radius:3px;
    white-space:nowrap; font-variant-numeric: tabular-nums;
}
.chip-price { min-width:44px; text-align:right; }

/* ── Type group dividers ── */
.type-header {
    display: flex; align-items:center; gap:0.5rem;
    font-size: 0.64rem; font-weight:800;
    letter-spacing: 0.14em; text-transform: uppercase;
    color: var(--type-txt);
    padding: 0.7rem 0 0.3rem;
    margin-top: 0.4rem;
}
.type-header::after { content:''; flex:1; height:1px; background:var(--border); }

/* ── Section headers ── */
.section-hdr {
    font-size: 0.64rem; font-weight:800;
    letter-spacing: 0.14em; text-transform:uppercase;
    color: var(--text-muted);
    border-bottom: 1px solid var(--border);
    padding-bottom: 0.4rem;
    margin: 1.6rem 0 0.6rem;
}

/* ── Stat boxes — editorial style ── */
.stat-box {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 1rem 0.8rem;
    text-align: center;
    position: relative;
    overflow: hidden;
}
.stat-box::before {
    content:'';
    position:absolute; top:0; left:0; right:0; height:2px;
    background: linear-gradient(90deg, var(--grad-b), var(--grad-a));
}
.stat-num {
    font-size:1.9rem; font-weight:900; color:var(--text);
    line-height:1; letter-spacing:-0.02em;
}
.stat-label {
    font-size:0.6rem; font-weight:800; letter-spacing:0.12em;
    text-transform:uppercase; color:var(--text-muted); margin-top:0.3rem;
}

/* ── Commander banner ── */
.cmd-banner {
    position: relative; overflow:hidden;
    background: var(--bg-panel);
    border: 1px solid var(--border-hi);
    border-radius: 8px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 1.2rem;
}
.cmd-banner::before {
    content:'';
    position:absolute; inset:0;
    background: radial-gradient(ellipse 60% 120% at 90% 50%, rgba(232,106,42,0.12) 0%, transparent 70%),
                radial-gradient(ellipse 40% 80% at 5% 50%,  rgba(42,212,200,0.08) 0%, transparent 60%);
    pointer-events:none;
}
.cmd-banner h2 {
    position:relative; margin:0 !important;
    font-size:1.5rem !important; font-weight:900 !important;
    letter-spacing:-0.02em !important; text-transform:uppercase;
}
.cmd-banner p  { position:relative; margin:0.3rem 0 0; color:var(--text-muted); font-size:0.8rem; letter-spacing:0.04em; }
.cmd-banner a  { color:var(--grad-b) !important; text-decoration:none; }
.cmd-banner a:hover { text-decoration:underline; }

/* ── Streamlit widget overrides ── */
.stButton>button {
    background: linear-gradient(135deg, var(--grad-a), #c45818) !important;
    color: #fff !important;
    font-family: 'Manrope',sans-serif !important;
    font-size: 0.75rem !important; font-weight:800 !important;
    letter-spacing:0.1em !important; text-transform:uppercase !important;
    border: none !important; border-radius:4px !important;
    padding: 0.5rem 1.6rem !important;
    transition: opacity 0.15s !important;
}
.stButton>button:hover { opacity:0.85 !important; }

/* Sliders */
[data-testid="stSlider"] [data-baseweb="slider"] [role="slider"] {
    background: var(--grad-a) !important;
}

div[data-testid="stSidebar"] {
    background: #080808 !important;
    border-right: 1px solid var(--border) !important;
}
div[data-testid="stSidebar"] * { color: var(--text) !important; }
div[data-testid="stSidebar"] .section-hdr { color: var(--text-muted) !important; }

section[data-testid="stMain"] > div { background: var(--bg) !important; }

.export-wrap { margin-top:1.8rem; padding-top:1.2rem; border-top:1px solid var(--border); }

/* ── Commander suggestion buttons — override the orange gradient style ── */
div[data-testid="stButton"] button[kind="secondary"],
div[data-testid="column"] .stButton>button {
    background: #121212 !important;
    color: #f2f2f2 !important;
    border: 1px solid #242424 !important;
    border-radius: 5px !important;
    font-size: 0.8rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.01em !important;
    text-transform: none !important;
    padding: 0.45rem 0.85rem !important;
    text-align: left !important;
    justify-content: flex-start !important;
}
div[data-testid="column"] .stButton>button:hover {
    background: #1a1a1a !important;
    border-color: #444 !important;
    opacity: 1 !important;
}

/* success/info/warning banners */
[data-testid="stAlert"] { border-radius:5px !important; }

/* ── Mana colour picker ── */
.color-picker-wrap {
    display:flex; gap:0.5rem; flex-wrap:wrap; margin:0.5rem 0 1rem;
}
.mana-btn {
    display:flex; align-items:center; justify-content:center;
    width:38px; height:38px; border-radius:50%;
    border:2px solid #333; background:#161616;
    font-size:1.1rem; cursor:pointer;
    transition:all 0.15s; user-select:none;
}
.mana-btn:hover  { border-color:#666; transform:scale(1.08); }
.mana-btn.active { border-color:#fff; box-shadow:0 0 10px rgba(255,255,255,0.25); transform:scale(1.08); }
.mana-W.active   { border-color:#f9faf4; box-shadow:0 0 10px rgba(249,250,244,0.4); }
.mana-U.active   { border-color:#4a9edd; box-shadow:0 0 10px rgba(74,158,221,0.4); }
.mana-B.active   { border-color:#888;    box-shadow:0 0 10px rgba(136,136,136,0.3); }
.mana-R.active   { border-color:#e05555; box-shadow:0 0 10px rgba(224,85,85,0.4); }
.mana-G.active   { border-color:#3dba74; box-shadow:0 0 10px rgba(61,186,116,0.4); }

/* ── Commander suggestion cards ── */
.cmd-suggestion {
    display:flex; align-items:center; justify-content:space-between;
    gap:0.6rem; padding:0.6rem 0.9rem;
    background:#121212; border:1px solid #242424; border-radius:5px;
    margin-bottom:0.25rem; cursor:pointer;
    transition:border-color 0.12s, background 0.12s;
    text-decoration:none;
}
.cmd-suggestion:hover { background:#1a1a1a; border-color:#444; }
.cmd-suggestion-name {
    font-size:0.875rem; font-weight:600; color:#f2f2f2;
    white-space:nowrap; overflow:hidden; text-overflow:ellipsis; flex:1;
}
.cmd-suggestion-decks {
    font-size:0.65rem; font-weight:700; color:#666;
    letter-spacing:0.06em; white-space:nowrap;
}
.cmd-no-results {
    font-size:0.8rem; color:#555; padding:0.8rem 0;
    text-align:center; font-style:italic;
}

/* ── Card image popup (inserted into parent DOM by JS) ── */
#edh-popup {
    position: fixed; display:none; z-index:999999;
    pointer-events: none;
    border-radius: 14px;
    box-shadow: 0 20px 60px rgba(0,0,0,0.95), 0 0 0 1px rgba(255,255,255,0.06);
    width: 244px; top:0; left:0;
}
#edh-popup img { width:244px; border-radius:14px; display:block; }
</style>
""", unsafe_allow_html=True)


# ── EDHREC ─────────────────────────────────────────────────────────────────────

def slugify(name: str) -> str:
    name = name.lower().strip()
    name = re.sub(r"[''`]", "", name)
    name = re.sub(r"[^a-z0-9\s-]", "", name)
    name = re.sub(r"\s+", "-", name)
    return name

@st.cache_data(show_spinner=False)
def fetch_edhrec_data(commander: str):
    slug = slugify(commander)
    url  = f"https://json.edhrec.com/pages/commanders/{slug}.json"
    try:
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        r.raise_for_status()
        return r.json(), slug
    except requests.HTTPError:
        return None, slug

def parse_edhrec_cards(data: dict) -> list[dict]:
    cards = []
    for section in data.get("container", {}).get("json_dict", {}).get("cardlists", []):
        for card in section.get("cardviews", []):
            name = card.get("name", "")
            if not name:
                continue
            syn = card.get("synergy", 0) or 0
            nd  = card.get("num_decks", 0) or 0
            pd_ = card.get("potential_decks", 1) or 1
            cards.append({
                "name":           name,
                "synergy":        round(syn * 100, 1),
                "num_decks":      nd,
                "inclusion_rate": round(nd / pd_ * 100, 1) if pd_ else 0,
                "section":        section.get("header", ""),
            })
    seen = {}
    for c in cards:
        n = c["name"]
        if n not in seen or c["synergy"] > seen[n]["synergy"]:
            seen[n] = c
    return sorted(seen.values(), key=lambda x: x["synergy"], reverse=True)


# ── Scryfall ───────────────────────────────────────────────────────────────────

@st.cache_data(show_spinner=False, ttl=3600)
def fetch_scryfall_bulk(card_names: tuple) -> dict:
    result = {}
    for i in range(0, len(card_names), 75):
        chunk = list(card_names[i:i+75])
        try:
            r = requests.post(
                "https://api.scryfall.com/cards/collection",
                json={"identifiers": [{"name": n} for n in chunk]},
                timeout=15,
            )
            r.raise_for_status()
            for card in r.json().get("data", []):
                name = card.get("name", "")
                usd  = card.get("prices", {}).get("usd") or card.get("prices", {}).get("usd_foil")
                result[name] = {
                    "price":     float(usd) if usd else 0.0,
                    "type_line": card.get("type_line", ""),
                }
        except Exception:
            pass
        time.sleep(0.1)
    return result



# ── Mana colour → EDHREC commander lookup ──────────────────────────────────────

MANA_SYMBOLS = {
    "W": ("⬜", "White",  "#f9faf4"),
    "U": ("🔵", "Blue",   "#0e68ab"),
    "B": ("⚫", "Black",  "#2a2a2a"),
    "R": ("🔴", "Red",    "#d3202a"),
    "G": ("🟢", "Green",  "#00733e"),
}

# EDHREC colour slug mapping — verified against live API
EDHREC_COLOR_SLUGS = {
    # Mono
    frozenset(["W"]):                   "mono-white",
    frozenset(["U"]):                   "mono-blue",
    frozenset(["B"]):                   "mono-black",
    frozenset(["R"]):                   "mono-red",
    frozenset(["G"]):                   "mono-green",
    # Guilds (2-colour)
    frozenset(["W","U"]):               "azorius",
    frozenset(["U","B"]):               "dimir",
    frozenset(["B","R"]):               "rakdos",
    frozenset(["R","G"]):               "gruul",
    frozenset(["G","W"]):               "selesnya",
    frozenset(["W","B"]):               "orzhov",
    frozenset(["U","R"]):               "izzet",
    frozenset(["B","G"]):               "golgari",
    frozenset(["R","W"]):               "boros",
    frozenset(["G","U"]):               "simic",
    # Shards & Wedges (3-colour)
    frozenset(["W","U","B"]):           "esper",
    frozenset(["U","B","R"]):           "grixis",
    frozenset(["B","R","G"]):           "jund",
    frozenset(["R","G","W"]):           "naya",
    frozenset(["G","W","U"]):           "bant",
    frozenset(["W","B","G"]):           "abzan",
    frozenset(["U","R","W"]):           "jeskai",
    frozenset(["B","G","U"]):           "sultai",
    frozenset(["R","W","B"]):           "mardu",
    frozenset(["G","U","R"]):           "temur",
    # 4-colour (Nephalia names)
    frozenset(["W","U","B","R"]):       "yore-tiller",   # sans-green
    frozenset(["U","B","R","G"]):       "glint-eye",     # sans-white
    frozenset(["B","R","G","W"]):       "dune-brood",    # sans-blue
    frozenset(["R","G","W","U"]):       "ink-treader",   # sans-black
    frozenset(["G","W","U","B"]):       "witch-maw",     # sans-red
    # 5-colour
    frozenset(["W","U","B","R","G"]):   "five-color",
}

@st.cache_data(show_spinner=False, ttl=3600)
def fetch_commanders_by_color(color_slug: str) -> list[dict]:
    """Fetch top commanders for a colour combo from EDHREC."""
    url = f"https://json.edhrec.com/pages/commanders/{color_slug}.json"
    try:
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        r.raise_for_status()
        data = r.json()
        commanders = []
        card_lists = data.get("container", {}).get("json_dict", {}).get("cardlists", [])
        for section in card_lists:
            for card in section.get("cardviews", []):
                name = card.get("name", "")
                if not name:
                    continue
                commanders.append({
                    "name":      name,
                    "num_decks": card.get("num_decks", 0) or 0,
                    "url":       card.get("url", ""),
                })
        # Sort by popularity
        commanders.sort(key=lambda x: x["num_decks"], reverse=True)
        return commanders[:10]
    except Exception:
        return []

# ── Type classification ────────────────────────────────────────────────────────

TYPE_ORDER = ["Creature","Instant","Sorcery","Artifact","Enchantment","Planeswalker","Land","Other"]
TYPE_ICONS = {
    "Creature":"🐉","Instant":"⚡","Sorcery":"🌀","Artifact":"⚙",
    "Enchantment":"✨","Planeswalker":"🧙","Land":"🏔","Other":"📜",
}

def classify_type(type_line: str) -> str:
    for t in ["Creature","Planeswalker","Instant","Sorcery","Artifact","Enchantment","Land"]:
        if t in (type_line or ""):
            return t
    return "Other"


# ── Moxfield CSV ───────────────────────────────────────────────────────────────

def parse_moxfield_csv(uploaded_file) -> set[str]:
    df = pd.read_csv(uploaded_file)
    name_col = next(
        (c for c in df.columns if c.strip().lower() in ("name","card name","cardname")), None
    )
    if not name_col:
        st.error("Could not find a 'Name' column. Export from Moxfield → Collection → Export → CSV.")
        return set()
    return set(df[name_col].dropna().str.strip().str.lower())


# ── Deck builder ───────────────────────────────────────────────────────────────

def build_deck(commander, edhrec_cards, collection, sf_data, target=99):
    owned, missing = [], []
    for card in edhrec_cards:
        name = card["name"]
        if name.lower() == commander.lower():
            continue
        sf    = sf_data.get(name, {})
        entry = {**card,
                 "price":     sf.get("price", 0.0),
                 "card_type": classify_type(sf.get("type_line", ""))}
        (owned if name.lower() in collection else missing).append(entry)
    owned.sort(key=lambda x: x["synergy"],   reverse=True)
    missing.sort(key=lambda x: x["synergy"], reverse=True)
    return owned, missing

def group_by_type(cards):
    groups = {t: [] for t in TYPE_ORDER}
    for c in cards:
        groups.get(c.get("card_type","Other"), groups["Other"]).append(c)
    return groups

def format_deck_export(commander, owned, missing, target=99) -> str:
    lines  = [f"1 {commander}", ""]
    groups = group_by_type(owned[:target])
    for t in TYPE_ORDER:
        grp = groups[t]
        if grp:
            lines += [f"// --- {t}s ---"] + [f"1 {c['name']}" for c in grp] + [""]
    needed = max(0, target - len(owned[:target]))
    if needed and missing:
        lines += ["// === Cards to Acquire ==="] + [f"1 {c['name']}" for c in missing[:needed]]
    return "\n".join(lines)


# ── HTML rendering ─────────────────────────────────────────────────────────────

def card_row_html(card, badge_cls, badge_label, max_syn):
    name  = card["name"]
    syn   = card["synergy"]
    pct   = max(0, min(100, syn / max_syn * 100)) if max_syn else 0
    price = f"${card['price']:.2f}" if card["price"] else "—"
    cls   = "owned" if "owned" in badge_cls else "missing"
    safe  = name.replace("'","&#39;").replace('"',"&quot;")
    return (
        f'<div class="card-row {cls}">'
        f'<span class="badge {badge_cls}">{badge_label}</span>'
        f'<span class="card-name" data-card="{safe}">{name}</span>'
        f'<div class="bar-wrap"><div class="bar-fill" style="width:{pct:.0f}%"></div></div>'
        f'<span class="chip">{syn:+.0f}%</span>'
        f'<span class="chip chip-price">{price}</span>'
        f'</div>'
    )

def render_typed_sections(cards, badge_cls, badge_label):
    groups  = group_by_type(cards)
    max_syn = max((c["synergy"] for c in cards), default=1) or 1
    parts   = []
    for t in TYPE_ORDER:
        grp = groups[t]
        if not grp:
            continue
        parts.append(
            f'<div class="type-header">{TYPE_ICONS[t]}&nbsp;{t}s&nbsp;·&nbsp;{len(grp)}</div>'
        )
        for c in grp:
            parts.append(card_row_html(c, badge_cls, badge_label, max_syn))
    st.markdown("\n".join(parts), unsafe_allow_html=True)


# ── UI ─────────────────────────────────────────────────────────────────────────

st.markdown("""
<div class="app-header">
  <div class="app-header-inner">
    <h1>EDH Deck <em>Forge</em></h1>
    <p>Powered by EDHREC &amp; Scryfall &nbsp;·&nbsp; Build smarter Commander decks</p>
  </div>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### ⚙ Settings")
    target_count = st.slider("Target deck size (excl. commander)", 60, 99, 99)
    max_missing  = st.slider("Max cards to acquire shown", 10, 60, 30)
    min_synergy  = st.slider("Min synergy score (%)", -20, 50, 0)
    st.markdown("---")
    st.markdown("""
**Export from Moxfield:**
1. Go to your Collection
2. Click **Export → CSV**
3. Upload the file here
""")

col_left, col_right = st.columns([1.1, 1.9], gap="large")

with col_left:
    st.markdown("### 🗂 Your Collection")
    uploaded = st.file_uploader("Upload Moxfield CSV", type=["csv"], label_visibility="collapsed")
    collection: set[str] = set()
    if uploaded:
        collection = parse_moxfield_csv(uploaded)
        st.success(f"✓ Loaded **{len(collection):,}** unique cards")

    st.markdown("---")

    # ── Mana colour picker ──────────────────────────────────────────────────────
    st.markdown("### 🎨 Browse by Colour")
    st.markdown("<p style='font-size:0.78rem;color:#555;margin:-0.4rem 0 0.8rem'>Toggle colours to see top commanders</p>", unsafe_allow_html=True)

    color_defs = [
        ("W", "☀️", "White"),
        ("U", "💧", "Blue"),
        ("B", "💀", "Black"),
        ("R", "🔥", "Red"),
        ("G", "🌲", "Green"),
    ]

    # on_change callback — store the new slug so the results block always re-renders
    def on_color_change():
        selected = [c for c, _, _ in color_defs if st.session_state.get(f"color_{c}", False)]
        slug = EDHREC_COLOR_SLUGS.get(frozenset(selected), None)
        st.session_state["current_color_slug"] = slug

    # Render toggles with on_change callback
    cols_mana = st.columns(5)
    for i, (code, emoji, label) in enumerate(color_defs):
        with cols_mana[i]:
            st.markdown(
                f"<div style='text-align:center;font-size:1.3rem;margin-bottom:0.1rem'>{emoji}</div>"
                f"<div style='text-align:center;font-size:0.52rem;color:#666;letter-spacing:0.07em;"
                f"text-transform:uppercase;margin-bottom:0.15rem'>{label}</div>",
                unsafe_allow_html=True
            )
            st.toggle("", key=f"color_{code}", label_visibility="collapsed",
                      on_change=on_color_change)

    # Read the slug from session state (set by on_change, always current)
    color_slug = st.session_state.get("current_color_slug", None)

    # Sync on first load in case toggles are already set
    if "current_color_slug" not in st.session_state:
        selected = [c for c, _, _ in color_defs if st.session_state.get(f"color_{c}", False)]
        color_slug = EDHREC_COLOR_SLUGS.get(frozenset(selected), None)
        st.session_state["current_color_slug"] = color_slug

    if color_slug:
        with st.spinner("Finding commanders..."):
            suggestions = fetch_commanders_by_color(color_slug)

        if suggestions:
            st.markdown(
                "<div style='font-size:0.62rem;font-weight:800;letter-spacing:0.1em;"
                "text-transform:uppercase;color:#555;margin:0.9rem 0 0.4rem'>"
                "Top Commanders — click to build</div>",
                unsafe_allow_html=True
            )
            # Use slug in key so buttons fully re-render when colour changes
            for cmd in suggestions:
                name      = cmd["name"]
                num_decks = cmd["num_decks"]
                label_txt = f"{name}   {num_decks:,} decks" if num_decks else name
                if st.button(label_txt, key=f"cmd_{color_slug}_{name}", use_container_width=True):
                    st.session_state["commander_chosen"] = name
                    st.rerun()
        else:
            st.markdown(
                "<div style='font-size:0.78rem;color:#555;padding:0.5rem 0;font-style:italic'>"
                "No commanders found for this combination.</div>",
                unsafe_allow_html=True
            )
    elif st.session_state.get("current_color_slug") == None and any(
        st.session_state.get(f"color_{c}", False) for c, _, _ in color_defs
    ):
        st.markdown(
            "<div style='font-size:0.78rem;color:#555;padding:0.5rem 0;font-style:italic'>"
            "No exact match — try a different combination.</div>",
            unsafe_allow_html=True
        )

    st.markdown("---")
    st.markdown("### 🧙 Commander")

    # Autocomplete: a visible native st.text_input that the user can type in,
    # PLUS a floating dropdown injected into the parent DOM by a zero-height iframe.
    # When the user picks a suggestion, the iframe JS writes directly into the
    # native input via the React native value setter — no hidden input needed.

    commander_input = st.text_input(
        "Commander name",
        key="commander_chosen",
        placeholder="e.g. Atraxa, Praetors' Voice",
        label_visibility="collapsed",
    )

    # Autocomplete dropdown — zero-height iframe that watches the native input
    # and injects a floating suggestion list into the parent document
    st.components.v1.html("""
<!DOCTYPE html><html><head>
<style>
html,body{margin:0;padding:0;background:transparent;overflow:hidden;}
#acDropdown{
    display:none; position:fixed;
    background:#1a1a1a; border:1px solid #555; border-radius:6px;
    max-height:260px; overflow-y:auto; z-index:2147483647;
    box-shadow:0 8px 32px rgba(0,0,0,0.85);
    font-family:'Manrope',sans-serif; min-width:200px;
}
.ac-item{
    padding:0.5rem 0.85rem; font-size:0.88rem; color:#f0f0f0;
    cursor:pointer; border-bottom:1px solid #2a2a2a;
}
.ac-item:last-child{border-bottom:none;}
.ac-item:hover,.ac-item.active{background:#2d2d2d;color:#fff;}
</style>
</head><body>
<div id="acDropdown"></div>
<script>
(function(){
  const pd  = window.parent.document;
  const drop = document.getElementById('acDropdown');
  // Move dropdown to parent body so it isn't clipped by the iframe
  pd.body.appendChild(drop);

  let timer, activeIdx=-1, items=[], watched=null;

  function getInput(){
      // Find the commander text input in the parent by placeholder text
      return pd.querySelector('input[placeholder*="Atraxa"]')
          || pd.querySelector('input[placeholder*="praetors"]')
          || pd.querySelector('input[data-testid="stTextInput"]');
  }

  function position(inp){
      const r = inp.getBoundingClientRect();
      drop.style.left  = r.left  + 'px';
      drop.style.top   = (r.bottom + 4) + 'px';
      drop.style.width = r.width + 'px';
  }

  function draw(list, inp){
      items=list; activeIdx=-1; drop.innerHTML='';
      if(!list.length){drop.style.display='none';return;}
      list.forEach((n,i)=>{
          const d=pd.createElement('div');
          d.className='ac-item'; d.textContent=n;
          d.addEventListener('mousedown', e=>{
              e.preventDefault();
              setVal(inp, n);
              drop.style.display='none';
          });
          drop.appendChild(d);
      });
      position(inp);
      drop.style.display='block';
  }

  function highlight(){
      [...drop.querySelectorAll('.ac-item')].forEach((el,i)=>
          el.classList.toggle('active',i===activeIdx));
  }

  function setVal(inp, val){
      // React-compatible value setter
      const setter=Object.getOwnPropertyDescriptor(
          window.parent.HTMLInputElement.prototype,'value').set;
      setter.call(inp,val);
      inp.dispatchEvent(new Event('input',{bubbles:true}));
  }

  function attach(inp){
      if(watched===inp) return;
      watched=inp;

      inp.addEventListener('input', ()=>{
          const q=inp.value.trim();
          clearTimeout(timer);
          if(q.length<2){drop.style.display='none';return;}
          timer=setTimeout(()=>{
              fetch('https://api.scryfall.com/cards/autocomplete?q='+
                    encodeURIComponent(q)+'&include_extras=false')
                .then(r=>r.json())
                .then(d=>draw((d.data||[]).slice(0,10),inp))
                .catch(()=>{drop.style.display='none';});
          },220);
      });

      inp.addEventListener('keydown', e=>{
          if(!items.length)return;
          if(e.key==='ArrowDown'){e.preventDefault();activeIdx=Math.min(activeIdx+1,items.length-1);highlight();}
          else if(e.key==='ArrowUp'){e.preventDefault();activeIdx=Math.max(activeIdx-1,0);highlight();}
          else if(e.key==='Enter'&&activeIdx>=0){e.preventDefault();setVal(inp,items[activeIdx]);drop.style.display='none';}
          else if(e.key==='Escape'){drop.style.display='none';}
      });

      inp.addEventListener('blur',()=>setTimeout(()=>{drop.style.display='none';},150));
  }

  // Poll until the input exists (Streamlit renders async)
  function poll(){
      const inp=getInput();
      if(inp){attach(inp);}
      setTimeout(poll,600);
  }

  pd.addEventListener('click', e=>{
      if(!e.target.closest('#acDropdown')&&!e.target.matches('input'))
          drop.style.display='none';
  });

  poll();
})();
</script>
</body></html>
""", height=0, scrolling=False)

    run = st.button("⚔ Forge Deck")


# ── Card artwork hover ─────────────────────────────────────────────────────────
# Injected as a full-height invisible iframe so its JS can reach window.parent.
# The popup div is appended directly to window.parent.document.body.
st.components.v1.html("""
<!DOCTYPE html>
<html><head><style>
html,body{margin:0;padding:0;background:transparent;overflow:hidden;}
</style></head>
<body>
<script>
(function(){
  const p = window.parent;
  const pd = p.document;

  // Create the popup once and attach to parent body
  let popup = pd.getElementById('edh-popup');
  if (!popup) {
    popup = pd.createElement('div');
    popup.id = 'edh-popup';
    popup.innerHTML = '<img id="edh-popup-img" src="" alt="Card preview" />';
    popup.style.cssText = [
      'position:fixed','display:none','z-index:999999',
      'pointer-events:none','border-radius:12px',
      'box-shadow:0 16px 48px rgba(0,0,0,0.9)',
      'width:240px','top:0','left:0'
    ].join(';');
    popup.querySelector('img').style.cssText = 'width:240px;border-radius:12px;display:block;';
    pd.body.appendChild(popup);
  }
  const img   = pd.getElementById('edh-popup-img');
  const cache = {};

  function show(name, x, y) {
    const go = url => {
      img.src = url;
      popup.style.display = 'block';
      place(x, y);
    };
    if (cache[name]) { go(cache[name]); return; }
    fetch('https://api.scryfall.com/cards/named?exact=' + encodeURIComponent(name))
      .then(r => r.json())
      .then(d => {
        const url = (d.image_uris && d.image_uris.normal)
                 || (d.card_faces && d.card_faces[0].image_uris
                     && d.card_faces[0].image_uris.normal);
        if (url) { cache[name] = url; go(url); }
      }).catch(()=>{});
  }

  function place(x, y) {
    let left = x + 20, top = y - 30;
    if (left + 240 > p.innerWidth)  left = x - 260;
    if (top  + 340 > p.innerHeight) top  = p.innerHeight - 350;
    if (top < 8) top = 8;
    popup.style.left = left + 'px';
    popup.style.top  = top  + 'px';
  }

  pd.addEventListener('mouseover', e => {
    const el = e.target.closest('[data-card]');
    if (el) show(el.dataset.card, e.clientX, e.clientY);
  });
  pd.addEventListener('mousemove', e => {
    if (popup.style.display === 'block') {
      const el = e.target.closest('[data-card]');
      if (el) place(e.clientX, e.clientY);
      else popup.style.display = 'none';
    }
  });
  pd.addEventListener('mouseout', e => {
    const el = e.target.closest('[data-card]');
    if (el) popup.style.display = 'none';
  });
})();
</script>
</body></html>
""", height=0, scrolling=False)


# ── Main results panel ─────────────────────────────────────────────────────────
with col_right:
    if run and commander_input:
        if not collection:
            st.warning("⚠ Upload your Moxfield CSV first.")
            st.stop()

        with st.spinner("Consulting the EDHREC oracles..."):
            data, slug = fetch_edhrec_data(commander_input)

        if data is None:
            st.error(f"**{commander_input}** not found on EDHREC. Use the autocomplete to find the exact name.")
            st.stop()

        with st.spinner("Parsing synergies..."):
            edhrec_cards = [c for c in parse_edhrec_cards(data) if c["synergy"] >= min_synergy]

        if not edhrec_cards:
            st.warning("No cards returned from EDHREC.")
            st.stop()

        all_names = tuple([c["name"] for c in edhrec_cards] + [commander_input])
        with st.spinner(f"Fetching card data from Scryfall ({len(all_names)} cards)..."):
            sf_data = fetch_scryfall_bulk(all_names)

        owned, missing  = build_deck(commander_input, edhrec_cards, collection, sf_data, target_count)
        cmd_price       = sf_data.get(commander_input, {}).get("price", 0.0)
        owned_used      = owned[:target_count]
        missing_used    = missing[:max(0, target_count - len(owned_used))]
        total_cost      = sum(c["price"] for c in owned_used) + sum(c["price"] for c in missing_used) + cmd_price

        # Commander banner
        st.markdown(f"""
        <div class="cmd-banner">
          <h2>{commander_input}</h2>
          <p>Commander &nbsp;·&nbsp;
             <a href="https://edhrec.com/commanders/{slug}" target="_blank">View on EDHREC ↗</a>
          </p>
        </div>""", unsafe_allow_html=True)

        # Stats row
        sc1, sc2, sc3, sc4 = st.columns(4)
        for col, num, label in [
            (sc1, len(owned_used),                     "Cards You Own"),
            (sc2, len(missing_used),                   "To Acquire"),
            (sc3, len(owned_used)+len(missing_used)+1, "Total Cards"),
            (sc4, f"${total_cost:,.0f}",               "Est. Cost"),
        ]:
            with col:
                st.markdown(
                    f'<div class="stat-box">'
                    f'<div class="stat-num">{num}</div>'
                    f'<div class="stat-label">{label}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )

        st.markdown("")

        # Owned cards
        st.markdown('<div class="section-hdr">✅ Cards You Own — grouped by type · sorted by synergy</div>',
                    unsafe_allow_html=True)
        if owned_used:
            render_typed_sections(owned_used, "badge-owned", "OWNED")
        else:
            st.info("No EDHREC recommendations matched your collection. Check your CSV or try a different commander.")

        # Missing cards
        st.markdown(f'<div class="section-hdr">🛒 Cards to Acquire — top {max_missing} by synergy</div>',
                    unsafe_allow_html=True)
        if missing[:max_missing]:
            render_typed_sections(missing[:max_missing], "badge-missing", "ACQUIRE")

        # Export
        st.markdown('<div class="export-wrap">', unsafe_allow_html=True)
        st.download_button(
            label="⬇ Export Deck List (.txt)",
            data=format_deck_export(commander_input, owned_used, missing_used, target_count),
            file_name=f"{slugify(commander_input)}_deck.txt",
            mime="text/plain",
        )
        st.markdown('</div>', unsafe_allow_html=True)

    elif not run:
        st.markdown("""
        <div style="text-align:center;padding:4rem 2rem;color:#444">
          <div style="font-size:3rem;margin-bottom:1rem">⚔</div>
          <div style="font-size:0.82rem;letter-spacing:0.12em;text-transform:uppercase;font-weight:700;color:#666">
            Upload your collection and enter a commander to begin
          </div>
        </div>""", unsafe_allow_html=True)
