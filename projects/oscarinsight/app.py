"""Tableau de bord - Prévision du nombre de récompenses aux Oscars (2010-2015)
Pipeline : collecte Selenium (page AJAX) -> nettoyage -> analyse -> modèle -> prévision
Lancement : streamlit run app.py
"""
import os, json
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sklearn.model_selection import LeaveOneGroupOut
from modeling import (VARIABLES, SOCLE, CANDIDATES, MODELES, Constante, _borner, construire_variables,
                      entrainer, decomposer_variance)

FICHIER = "oscars_films.csv"
MODELE_DEFAUT = "ZT-Poisson"
VARIABLES_DEFAUT = SOCLE + ["nom_carre"]          # le socle nominations + annee_c est toujours inclus
COLONNES_MODELING = {"titre": "title", "annee": "year", "recompenses": "awards",
                     "url_source": "source_url", "date_collecte": "collected_at"}
EN_LIGNE = os.path.exists("/mount/src")   # vrai sur Streamlit Community Cloud : pas de navigateur pour Selenium
OR, OR_FONCE, OR_CLAIR = "#f5c542", "#b8860b", "#fde68a"
PALETTE_ANNEES = {2010: "#2563eb", 2011: "#16a34a", 2012: "#f97316", 2013: "#9333ea", 2014: "#0891b2", 2015: "#e11d48"}
COUL_ANNEES = {str(k): v for k, v in PALETTE_ANNEES.items()}
ORDRE_ANNEES = {"annee": [str(k) for k in PALETTE_ANNEES]}

st.set_page_config(page_title="OscarInsight - Prévision des Oscars", page_icon=":material/trophy:", layout="wide")

# ---------------------------------------------------------------- Style
st.markdown("""
<style>
.stApp { background: radial-gradient(1200px 600px at 70% -10%, #2a2410 0%, #0d0f1a 45%, #090b14 100%); }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #1c1a12 0%, #12131c 55%, #0d0f18 100%);
                            border-right: 1px solid rgba(245,197,66,.15); }
[data-testid="stSidebar"] * { color: #e2e8f0; }
[data-testid="stSidebarNav"]::before { content: "🏆  OscarInsight"; white-space: pre;
    display: block; text-align: center; color: #fff; font-size: 1.35rem; font-weight: 800; line-height: 1.6;
    padding: 0 0 1.1rem 0; margin-bottom: .6rem; border-bottom: 1px solid rgba(245,197,66,.2); }
[data-testid="stSidebarNav"] a { border-radius: 12px; padding: .45rem .8rem; margin: .12rem 0; }
[data-testid="stSidebarNav"] a span { font-weight: 600; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: linear-gradient(90deg, #b8860b, #f5c542);
                            box-shadow: 0 6px 18px rgba(245,197,66,.35); }
[data-testid="stSidebarNav"] a[aria-current="page"] span { color: #1a1505 !important; }
[data-testid="stSidebarNav"] a:hover { background: rgba(245,197,66,.14); }
.block-container { padding-top: 2.2rem; max-width: 1250px; }
.projet { background: rgba(255,255,255,.05); border: 1px solid rgba(245,197,66,.18); border-radius: 14px;
          padding: .9rem 1rem; font-size: .82rem; line-height: 1.5; }
.projet b { color: #f5c542; }
.hero { position: relative; overflow: hidden; border-radius: 22px; padding: 2.4rem 2.4rem 2.1rem 2.4rem;
        background: linear-gradient(120deg, #1a1505 0%, #5c4306 45%, #b8860b 100%);
        border: 1px solid rgba(245,197,66,.35); box-shadow: 0 20px 50px rgba(184,134,11,.3); margin-bottom: 1.4rem; }
.hero h1 { color: #fff; font-size: 2.15rem; line-height: 1.2; margin: 0 0 .7rem 0; max-width: 64%; }
.hero p { color: #fef3c7; font-size: 1.05rem; margin: 0 0 1.1rem 0; max-width: 60%; }
.chip { display: inline-block; background: rgba(0,0,0,.3); border: 1px solid rgba(253,230,138,.35);
        color: #fff; padding: .3rem .85rem; border-radius: 999px; font-size: .85rem; font-weight: 600; margin: 0 .4rem .4rem 0; }
.hero svg { position: absolute; right: 2.4rem; bottom: 0; opacity: .95; }
.titre { position: relative; overflow: hidden; border-radius: 18px; padding: 1.4rem 1.8rem; margin-bottom: 1.3rem;
         background: linear-gradient(120deg, #1a1505 0%, #7a5a08 60%, #b8860b 100%);
         border: 1px solid rgba(245,197,66,.3); box-shadow: 0 14px 34px rgba(184,134,11,.25); }
.titre h2 { color: #fff; margin: 0; font-size: 1.65rem; }
.titre p { color: #fef3c7; margin: .35rem 0 0 0; }
.kpi { background: linear-gradient(135deg, var(--c) 0%, var(--d) 100%); border-radius: 14px; padding: 1rem 2.6rem 2.4rem 1.15rem;
       height: 100%; min-height: 132px; position: relative; overflow: hidden; box-shadow: 0 12px 28px var(--o); }
.kpi .lab { color: rgba(255,255,255,.88) !important; font-size: .78rem; font-weight: 700; letter-spacing: .06em;
            text-transform: uppercase; position: relative; z-index: 2; }
.kpi .ic { position: absolute; top: .8rem; right: .95rem; font-size: 1.15rem; opacity: .9; z-index: 2; }
.kpi .val { color: #fff !important; font-size: clamp(1.35rem, 2vw, 2rem); font-weight: 800; line-height: 1.2;
            white-space: nowrap; margin-top: .35rem; position: relative; z-index: 2; }
.kpi .sub { color: rgba(255,255,255,.8) !important; font-size: .78rem; margin-top: .2rem; position: relative; z-index: 2; }
.kpi svg { position: absolute; left: 0; right: 0; bottom: 0; width: 100%; height: 34px; z-index: 1; }
.section { color: #e2e8f0; font-size: .82rem; font-weight: 800; letter-spacing: .08em; text-transform: uppercase;
           border-left: 3px solid #f5c542; padding: .15rem 0 .15rem .65rem; margin: 1.2rem 0 .6rem 0; }
.etapes { display: flex; flex-wrap: wrap; align-items: stretch; justify-content: space-between; gap: .5rem; margin: .2rem 0 1.4rem 0; }
.etape { flex: 1; min-width: 130px; background: rgba(255,255,255,.04); border: 1px solid rgba(245,197,66,.18);
         border-radius: 14px; padding: .85rem .8rem; text-align: center; color: #e2e8f0; font-weight: 700; }
.etape .ic { font-size: 1.5rem; display: block; margin-bottom: .2rem; }
.etape .d { font-weight: 400; color: #94a3b8; font-size: .78rem; }
.fleche { color: #f5c542; font-size: 1.3rem; font-weight: 800; align-self: center; }
.prev { background: linear-gradient(120deg, #5c4306 0%, #b8860b 55%, #f5c542 100%); border-radius: 22px; padding: 1.7rem;
        text-align: center; box-shadow: 0 18px 40px rgba(245,197,66,.28); border: 1px solid rgba(253,230,138,.4); }
.prev .lab { color: #fef3c7; font-size: 1rem; font-weight: 600; }
.prev .val { font-size: 3.1rem; font-weight: 800; color: #fff; line-height: 1.15; }
.prev .val span { font-size: 1.3rem; font-weight: 700; }
.prev .stat { font-size: 1.7rem; letter-spacing: .15rem; margin: .2rem 0 .3rem 0; }
.prev .int { color: #fef9c3; font-size: .95rem; }
div[data-testid="stPlotlyChart"] { background: #14161f; border: 1px solid rgba(245,197,66,.12); border-radius: 14px;
                                   padding: .5rem; box-shadow: 0 10px 28px rgba(0,0,0,.35); }
[data-testid="stVerticalBlockBorderWrapper"] { background: #14161f; border-radius: 14px !important;
                                                border-color: rgba(245,197,66,.18) !important; }
.stTabs [data-baseweb="tab-list"] { gap: .4rem; }
.stTabs [data-baseweb="tab"] { background: rgba(255,255,255,.05); border-radius: 10px; padding: .4rem .9rem; }
.stTabs [aria-selected="true"] { background: #b8860b !important; }
.stTabs [aria-selected="true"] p { color: #fff !important; }
[data-testid="stWidgetLabel"] p { color: #e2e8f0 !important; font-weight: 600; font-size: .95rem; }
[data-testid="stCaptionContainer"] p { color: #94a3b8 !important; }
.form-titre { color: #f5c542; font-weight: 800; font-size: .8rem; letter-spacing: .08em; text-transform: uppercase;
              margin: .2rem 0 .4rem 0; padding-bottom: .3rem; border-bottom: 1px solid rgba(245,197,66,.2); }
.stApp p, .stApp li, .stApp label { color: #e2e8f0; }
</style>
""", unsafe_allow_html=True)

# Statuette stylisée et barres dorées pour le bandeau d'accueil
STATUETTE_SVG = (
    '<svg width="250" height="150" viewBox="0 0 250 150">'
    + "".join(f'<rect x="{8 + i*20}" y="{150 - h}" width="13" height="{h}" rx="3" fill="rgba(253,230,138,{.25 + i*.05:.2f})"/>'
              for i, h in enumerate([18, 24, 22, 34, 40, 52, 66, 84]))
    + '<g transform="translate(185,8)" fill="#fde68a">'
      '<circle cx="22" cy="12" r="10"/><rect x="13" y="22" width="18" height="44" rx="8"/>'
      '<rect x="15" y="64" width="14" height="44" rx="5"/><rect x="5" y="108" width="34" height="10" rx="2"/>'
      '<rect x="0" y="118" width="44" height="14" rx="2" fill="#f5c542"/></g></svg>')

TEINTES = {"or": ("#d4a017", "#7a5a08"), "bleu": ("#2563eb", "#1e3a8a"), "vert": ("#16a34a", "#166534"),
           "violet": ("#7c3aed", "#4c1d95"), "rose": ("#e11d48", "#9f1239"), "cyan": ("#0891b2", "#155e75")}


def titre(texte, sous_titre=""):
    st.markdown(f'<div class="titre"><h2>{texte}</h2><p>{sous_titre}</p></div>', unsafe_allow_html=True)


def section(texte):
    st.markdown(f'<div class="section">{texte}</div>', unsafe_allow_html=True)


def sparkline(valeurs):
    v = np.asarray(valeurs, dtype=float)
    if len(v) < 2 or np.ptp(v) == 0:
        return ""
    x = np.linspace(0, 200, len(v)); y = 56 - (v - v.min()) / np.ptp(v) * 40
    pts = " ".join(f"{a:.1f},{b:.1f}" for a, b in zip(x, y))
    return (f'<svg viewBox="0 0 200 58" preserveAspectRatio="none"><polygon points="0,58 {pts} 200,58" '
            f'fill="#ffffff" fill-opacity=".13"/><polyline points="{pts}" fill="none" stroke="#ffffff" '
            f'stroke-opacity=".45" stroke-width="1.8"/></svg>')


def kpi(col, label, valeur, sous="", teinte="or", icone="", courbe=None):
    c, d = TEINTES[teinte]
    col.markdown(f'<div class="kpi" style="--c:{c}; --d:{d}; --o:{c}40"><div class="ic">{icone}</div>'
                 f'<div class="lab">{label}</div><div class="val">{valeur}</div><div class="sub">{sous}</div>'
                 f'{sparkline(courbe) if courbe is not None else ""}</div>', unsafe_allow_html=True)


def virgule(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


def style_fig(fig, h=420):
    titre_fig = fig.layout.title.text
    fig.update_layout(height=h, margin=dict(l=20, r=20, t=58, b=20), paper_bgcolor="#14161f", plot_bgcolor="#14161f",
                      separators=", ", font=dict(family="Source Sans Pro, sans-serif", color="#cbd5e1", size=13),
                      legend=dict(orientation="h", y=-0.22, x=0, title_text="", font=dict(color="#cbd5e1")),
                      title=dict(text=titre_fig.upper() if titre_fig else None, x=0.01, xanchor="left",
                                 font=dict(size=14, color="#e2e8f0", family="Source Sans Pro, sans-serif")),
                      hoverlabel=dict(bgcolor="#0f1118", font_size=13, font_color="#f8fafc", bordercolor=OR))
    for axe in (fig.update_xaxes, fig.update_yaxes):
        axe(gridcolor="rgba(148,163,184,.12)", zerolinecolor="rgba(148,163,184,.2)",
            linecolor="rgba(148,163,184,.25)", automargin=True, title_standoff=12)
    return fig


def jauge(valeur, mini, maxi, titre_j, suffixe="", repere=None, couleur=OR, h=260, format_v=",.1f"):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=valeur,
        number=dict(suffix=suffixe, font=dict(size=28, color="#f8fafc"), valueformat=format_v),
        title=dict(text=titre_j.upper(), font=dict(size=13, color="#e2e8f0")),
        gauge=dict(axis=dict(range=[mini, maxi], tickcolor="#64748b", tickfont=dict(color="#94a3b8", size=11)),
                   bar=dict(color=couleur, thickness=.32), bgcolor="#0f1118", borderwidth=0,
                   steps=[dict(range=[mini, maxi], color="rgba(148,163,184,.12)")],
                   threshold=dict(line=dict(color="#f97316", width=4), thickness=.85, value=repere) if repere is not None else None)))
    fig.update_layout(height=h, margin=dict(l=45, r=45, t=70, b=15), paper_bgcolor="#14161f", separators=", ",
                      font=dict(family="Source Sans Pro, sans-serif", color="#cbd5e1"))
    return fig


# ---------------------------------------------------------------- Données et modèle
@st.cache_data(show_spinner=False)
def charger(_stamp):
    df = pd.read_csv(FICHIER)
    df["titre"] = df["titre"].str.strip()
    df["best_picture"] = df["best_picture"].astype(str).str.lower().eq("true")
    df["taux"] = df["recompenses"] / df["nominations"]
    return df.sort_values(["annee", "recompenses"], ascending=[True, False]).reset_index(drop=True)


@st.cache_data(show_spinner="Validation des modèles...")
def evaluation(stamp):
    """MAE en validation par cérémonie : chaque année est prédite par un modèle entraîné sur les cinq autres."""
    d = construire_variables(DF_MODELE)
    y = d["awards"].to_numpy(float)
    candidats = {"Prévision naïve": (lambda: Constante("un"), SOCLE),
                 "Forêt aléatoire": (MODELES["Random Forest"].fabrique, VARIABLES_DEFAUT),
                 "Poisson (scikit-learn)": (MODELES["Poisson pénalisé"].fabrique, VARIABLES_DEFAUT),
                 MODELE_DEFAUT: (MODELES[MODELE_DEFAUT].fabrique, VARIABLES_DEFAUT)}
    mae = {}
    for nom, (fabrique, cols) in candidats.items():
        erreurs = np.zeros(len(d))
        for tr, te in LeaveOneGroupOut().split(d, groups=d["year"]):
            m = fabrique().fit(d.iloc[tr][cols], y[tr])
            erreurs[te] = np.abs(y[te] - _borner(m.predict(d.iloc[te][cols]), d.iloc[te]["nominations"]))
        mae[nom] = float(erreurs.mean())
    return mae


@st.cache_resource(show_spinner="Entraînement du modèle...")
def modele_entraine(stamp, modele_id, variables, _df):
    return entrainer(_df, modele_id, list(variables))


@st.cache_data(show_spinner=False)
def prevoir(stamp, modele_id, variables, annee, nominations, titre=""):
    m = modele_entraine(stamp, modele_id, variables, DF_MODELE)
    return m.predire(annee, nominations, titre=titre or None)


@st.cache_data(show_spinner=False)
def courbe(stamp, modele_id, variables, annee, titre=""):
    m = modele_entraine(stamp, modele_id, variables, DF_MODELE)
    noms = np.arange(1, 15)
    x = construire_variables(pd.DataFrame({"year": annee, "title": titre, "nominations": noms}))[m.variables]
    return pd.DataFrame({"nominations": noms, "prevision": np.clip(m.modele.predict(x), 1, noms)})


@st.cache_data(show_spinner=False)
def decomposition(stamp, modele_id, variables):
    dv = decomposer_variance(DF_MODELE, modele_id, list(variables), avec_cv=True)
    return dv, dict(dv.attrs)


for f in (FICHIER,):
    if not os.path.exists(f):
        st.error(f"Le fichier « {f} » est introuvable. Lancez d'abord la collecte (scraper_oscars.py).")
        st.stop()

data = charger(os.path.getmtime(FICHIER))
STAMP = os.path.getmtime(FICHIER)
DF_MODELE = data.rename(columns=COLONNES_MODELING).drop(columns="taux")   # colonnes attendues par modeling.py
PERF = evaluation(STAMP)
MAE = PERF[MODELE_DEFAUT]
A_MIN, A_MAX = int(data.annee.min()), int(data.annee.max())
GAIN = 100 * (1 - MAE / PERF["Prévision naïve"])
DATE_COLLECTE = pd.to_datetime(str(data["date_collecte"].iloc[0])[:10]).strftime("%d/%m/%Y") if "date_collecte" in data else "-"
URL_SOURCE = str(data["url_source"].iloc[0]) if "url_source" in data else "https://www.scrapethissite.com/pages/ajax-javascript/"


courbe_modele = courbe(STAMP, MODELE_DEFAUT, tuple(VARIABLES_DEFAUT), A_MAX)
moy_par_nom = data.groupby("nominations")["recompenses"].mean().reset_index()


# ================================================================ Pages
def page_accueil():
    st.markdown(f"""
    <div class="hero">
      <h1>Combien d'Oscars un film peut-il remporter ?</h1>
      <p>{len(data)} films primés aux Oscars de {A_MIN} à {A_MAX}, collectés avec Selenium sur une page AJAX,
      analysés, puis un modèle pour prévoir le nombre de récompenses à partir des nominations.</p>
      <span class="chip">🎬 {len(data)} films · {data.annee.nunique()} cérémonies</span>
      <span class="chip">🌐 Selenium</span><span class="chip">📈 {MODELE_DEFAUT}</span>
      {STATUETTE_SVG}
    </div>
    <div class="etapes">
      <div class="etape"><span class="ic">🌐</span>Collecte<div class="d">Selenium, clic sur chaque année</div></div><span class="fleche">➜</span>
      <div class="etape"><span class="ic">🧹</span>Contrôle<div class="d">doublons, cohérence</div></div><span class="fleche">➜</span>
      <div class="etape"><span class="ic">📊</span>Analyse<div class="d">nominations et récompenses</div></div><span class="fleche">➜</span>
      <div class="etape"><span class="ic">🌲</span>Modélisation<div class="d">Poisson tronqué, forêt aléatoire</div></div><span class="fleche">➜</span>
      <div class="etape"><span class="ic">🏆</span>Prévision<div class="d">récompenses d'un film</div></div>
    </div>""", unsafe_allow_html=True)

    par_annee = data.groupby("annee").agg(films=("titre", "size"), rec=("recompenses", "sum"))
    c = st.columns(4)
    kpi(c[0], "Films primés", len(data), f"{data.annee.nunique()} cérémonies, {A_MIN}-{A_MAX}", "or", "🎬",
        par_annee.films.values)
    kpi(c[1], "Récompenses distribuées", int(data.recompenses.sum()), f"≈ {par_annee.rec.mean():.0f} par cérémonie",
        "bleu", "🏆", par_annee.rec.values)
    kpi(c[2], "Nominations par film", virgule(data.nominations.mean(), 1), f"médiane : {data.nominations.median():.0f}",
        "violet", "📋", np.bincount(data.nominations))
    kpi(c[3], "Erreur du modèle", f"± {virgule(MAE)}", "récompense d'écart en moyenne",
        "vert", "🎯", np.sort(courbe_modele.prevision.values))

    st.write("")
    g1, g2 = st.columns([3, 2])
    fig = px.scatter(data, x="nominations", y="recompenses", color=data.annee.astype(str),
                     color_discrete_map=COUL_ANNEES, category_orders=ORDRE_ANNEES, hover_name="titre",
                     hover_data={"annee": True, "nominations": True, "recompenses": True},
                     title="Récompenses selon les nominations", opacity=.75)
    fig.update_traces(marker=dict(size=10, line=dict(color="#0f1118", width=1)))
    fig.add_scatter(x=moy_par_nom.nominations, y=moy_par_nom.recompenses, mode="lines+markers", name="Moyenne observée",
                    line=dict(color=OR, width=3), marker=dict(size=7))
    fig.update_layout(xaxis_title="Nominations", yaxis_title="Récompenses")
    g1.plotly_chart(style_fig(fig, 420), width="stretch", theme=None)

    perf = pd.DataFrame({"Modèle": list(PERF), "MAE": list(PERF.values())})
    fig = px.bar(perf, x="MAE", y="Modèle", orientation="h", color="Modèle", text="MAE",
                 color_discrete_sequence=["#475569", "#16a34a", "#2563eb", OR], title="Erreur moyenne par modèle (MAE)")
    fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
    fig.update_layout(showlegend=False, xaxis_title="MAE (récompenses)", yaxis_title="",
                      xaxis_range=[0, max(perf.MAE) * 1.25])
    g2.plotly_chart(style_fig(fig, 420), width="stretch", theme=None)
    st.caption("Erreurs mesurées en validation par cérémonie : chaque année est prédite par un modèle entraîné "
               "sur les cinq autres. La prévision naïve donne 1 récompense à tous les films.")

    g3, g4 = st.columns([3, 2])
    top = data.sort_values(["recompenses", "nominations"], ascending=False).head(10).iloc[::-1]
    top = top.assign(film=top.titre + " (" + top.annee.astype(str) + ")")
    fig = px.bar(top, x="recompenses", y="film", orientation="h", text="recompenses", color="recompenses",
                 color_continuous_scale=[[0, OR_FONCE], [1, OR_CLAIR]],
                 hover_data={"nominations": True, "recompenses": True, "film": False},
                 title="Les 10 films les plus récompensés")
    fig.update_traces(textposition="outside", textfont=dict(color="#e2e8f0"))
    fig.update_layout(xaxis_title="Récompenses", yaxis_title="", coloraxis_showscale=False,
                      xaxis_range=[0, top.recompenses.max() + 1])
    g3.plotly_chart(style_fig(fig, 380), width="stretch", theme=None)
    g4.plotly_chart(jauge(GAIN, 0, 100, "Gain sur la prévision naïve", " %", couleur="#22c55e", h=380, format_v=".0f"),
                    width="stretch", theme=None)


def page_analyse():
    titre("Nominations et récompenses", "Filtrer les cérémonies, survoler les points pour voir les films")
    f1, f2 = st.columns([3, 2])
    annees = f1.multiselect("Cérémonies affichées", sorted(data.annee.unique()), default=sorted(data.annee.unique()),
                            help="Retirer ou ajouter des années à comparer.")
    nmin, nmax = int(data.nominations.min()), int(data.nominations.max())
    noms = f2.slider("Nombre de nominations", nmin, nmax, (nmin, nmax),
                     help="Faire glisser les deux poignées pour fixer le minimum et le maximum.")
    sel = data[data.annee.isin(annees) & data.nominations.between(*noms)]
    if sel.empty:
        st.info("Aucun film ne correspond aux filtres.")
        return

    c = st.columns(4)
    kpi(c[0], "Films", len(sel), f"{sel.annee.nunique()} cérémonies", "or", "🎬", np.bincount(sel.nominations))
    kpi(c[1], "Récompenses par film", virgule(sel.recompenses.mean()), f"médiane : {sel.recompenses.median():.0f}",
        "bleu", "🏆", np.bincount(sel.recompenses))
    kpi(c[2], "Taux de conversion", f"{100 * sel.recompenses.sum() / sel.nominations.sum():.0f} %",
        "récompenses / nominations", "vert", "🎯")
    kpi(c[3], "Corrélation", virgule(sel.nominations.corr(sel.recompenses)) if len(sel) > 2 else "-",
        "nominations et récompenses", "violet", "📈")
    st.write("")

    t1, t2, t3, t4 = st.tabs([":material/scatter_plot: Relation", ":material/calendar_month: Par cérémonie",
                              ":material/leaderboard: Classement des films", ":material/flag: Best Picture"])
    with t1:
        a, b = st.columns([3, 2])
        fig = px.scatter(sel, x="nominations", y="recompenses", size="recompenses", color=sel.annee.astype(str),
                         color_discrete_map=COUL_ANNEES, category_orders=ORDRE_ANNEES, hover_name="titre",
                         title="Récompenses selon les nominations", opacity=.75, size_max=22)
        fig.add_scatter(x=courbe_modele.nominations, y=courbe_modele.prevision, mode="lines", name="Prévision du modèle",
                        line=dict(color=OR, width=3, dash="dot"))
        fig.update_layout(xaxis_title="Nominations", yaxis_title="Récompenses", xaxis_range=[0.3, 14.7])
        a.plotly_chart(style_fig(fig, 460), width="stretch", theme=None)
        dist = sel.recompenses.value_counts().sort_index().reset_index()
        fig = px.bar(dist, x="recompenses", y="count", text="count", title="Répartition des récompenses",
                     color_discrete_sequence=[OR])
        fig.update_layout(xaxis_title="Récompenses par film", yaxis_title="Nombre de films", xaxis_dtick=1)
        b.plotly_chart(style_fig(fig, 460), width="stretch", theme=None)
    with t2:
        pa = (sel.groupby("annee").agg(Films=("titre", "size"), Nominations=("nominations", "sum"),
                                       Récompenses=("recompenses", "sum"), Moyenne=("recompenses", "mean"))
              .round(2).reset_index())
        a, b = st.columns(2)
        fig = px.bar(pa, x="annee", y="Récompenses", text="Récompenses", color=pa.annee.astype(str),
                     color_discrete_map=COUL_ANNEES, category_orders=ORDRE_ANNEES,
                     title="Récompenses distribuées par cérémonie")
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Récompenses", xaxis_dtick=1)
        a.plotly_chart(style_fig(fig), width="stretch", theme=None)
        fig = px.box(sel, x=sel.annee.astype(str), y="nominations", color=sel.annee.astype(str),
                     color_discrete_map=COUL_ANNEES, category_orders=ORDRE_ANNEES, points="all",
                     hover_name="titre", title="Nominations des films par cérémonie")
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Nominations")
        b.plotly_chart(style_fig(fig), width="stretch", theme=None)
        st.dataframe(pa, hide_index=True, width="stretch", column_config={
            "annee": st.column_config.NumberColumn("Cérémonie", format="%d"),
            "Moyenne": st.column_config.NumberColumn("Récompenses par film", format="%.2f")})
    with t3:
        cl = sel.sort_values(["recompenses", "nominations"], ascending=False)
        st.dataframe(cl[["titre", "annee", "nominations", "recompenses", "taux", "best_picture"]], hide_index=True,
                     width="stretch", height=440, column_config={
                         "titre": "Film", "annee": st.column_config.NumberColumn("Année", format="%d"),
                         "nominations": "Nominations",
                         "recompenses": st.column_config.ProgressColumn("Récompenses", format="%d", min_value=0,
                                                                        max_value=int(data.recompenses.max())),
                         "taux": st.column_config.NumberColumn("Taux de conversion", format="percent"),
                         "best_picture": st.column_config.CheckboxColumn("Best Picture")})
    with t4:
        bp = sel[sel.best_picture].sort_values("annee")
        a, b = st.columns([2, 3])
        comp = sel.groupby("best_picture")[["nominations", "recompenses"]].mean().reset_index()
        comp["Groupe"] = comp.best_picture.map({True: "Best Picture", False: "Autres films"})
        comp = comp.melt(id_vars="Groupe", value_vars=["nominations", "recompenses"], var_name="Mesure", value_name="Moyenne")
        comp["Mesure"] = comp.Mesure.str.capitalize()
        fig = px.bar(comp, x="Mesure", y="Moyenne", color="Groupe", barmode="group", text_auto=".1f",
                     color_discrete_map={"Best Picture": OR, "Autres films": "#475569"},
                     title="Best Picture face aux autres films")
        fig.update_layout(xaxis_title="", yaxis_title="Moyenne par film")
        a.plotly_chart(style_fig(fig, 400), width="stretch", theme=None)
        with b:
            section("Lauréats de l'Oscar du meilleur film")
            st.dataframe(bp[["annee", "titre", "nominations", "recompenses"]], hide_index=True, width="stretch",
                         column_config={"annee": st.column_config.NumberColumn("Année", format="%d"), "titre": "Film",
                                        "nominations": "Nominations", "recompenses": "Récompenses"})
            st.caption("Best Picture n'est pas utilisé par le modèle : c'est lui-même une récompense, connue "
                       "seulement après la cérémonie.")


def page_prevision():
    titre("Prévoir les récompenses d'un film", "Saisir l'année et les nominations : la prévision se met à jour aussitôt")
    gauche, droite = st.columns([2, 3], gap="large")
    with gauche:
        with st.container(border=True):
            st.markdown('<div class="form-titre">1 · Cérémonie</div>', unsafe_allow_html=True)
            annee = st.number_input("Année de la cérémonie", min_value=2000, max_value=2035, value=A_MAX, step=1,
                                    help=f"Le modèle a été entraîné sur les cérémonies {A_MIN} à {A_MAX}.")
            st.markdown('<div class="form-titre">2 · Film</div>', unsafe_allow_html=True)
            titre_film = st.text_input("Titre du film (facultatif)", "", placeholder="ex. : Mon film",
                                       help="Requis seulement si une variable tirée du titre est choisie "
                                            "dans « Décomposition de la variance ».")
            nominations = st.slider("Nombre de nominations", 1, 14, 6, help="Nombre de catégories où le film est nommé.")
            ecart = st.segmented_control("Films comparables : écart de nominations accepté", [0, 1, 2], default=1,
                                         format_func=lambda v: f"± {v}",
                                         help="Les films de la base dont le nombre de nominations est proche.")
            ecart = 1 if ecart is None else ecart

    variables = tuple(SOCLE + st.session_state.setdefault("variables_modele", VARIABLES_DEFAUT[len(SOCLE):]))
    if any(VARIABLES[v].besoin_titre for v in variables) and not titre_film.strip():
        droite.warning("Saisissez le titre du film : il est requis par les variables tirées du titre choisies "
                       "dans « Décomposition de la variance ».", icon=":material/edit:")
        section_variance(variables)
        return
    res = prevoir(STAMP, MODELE_DEFAUT, variables, annee, nominations, titre_film.strip())
    prev = res["moyenne"]
    if res["intervalle"] is not None:
        bas, haut = res["intervalle"]
        texte_int = (f"Intervalle de prévision à {res['niveau']:.0%} : {bas} à {haut} · médiane : {res['mediane']}"
                     .replace("%", " %"))
    else:
        bas, haut = max(1.0, prev - MAE), prev + MAE
        texte_int = f"Fourchette indicative : {virgule(bas, 1)} à {virgule(haut, 1)} (± {virgule(MAE)}, erreur moyenne du modèle)"
    nom_affiche = titre_film.strip() or "Votre film"
    comparables = data[(data.nominations - nominations).abs() <= ecart].copy()
    comparables["distance"] = (comparables.nominations - nominations).abs()
    comparables = comparables.sort_values(["distance", "recompenses"], ascending=[True, False])

    with droite:
        st.markdown(f"""<div class="prev"><div class="lab">{nom_affiche} · {nominations} nominations · cérémonie {annee}</div>
            <div class="stat">{"🏆" * int(round(prev))}</div>
            <div class="val">{virgule(prev, 1)} <span>récompense{"s" if prev >= 1.5 else ""} prévue{"s" if prev >= 1.5 else ""}</span></div>
            <div class="int">{texte_int}</div></div>""",
                    unsafe_allow_html=True)
        for avertissement in res["avertissements"]:
            st.caption(avertissement)
        st.write("")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=data.nominations, y=data.recompenses, mode="markers", name="Films primés 2010-2015",
                                 marker=dict(color="#64748b", size=9, opacity=.55), text=data.titre,
                                 hovertemplate="%{text}<br>%{x} nominations<br>%{y} récompenses<extra></extra>"))
        if len(comparables):
            fig.add_trace(go.Scatter(x=comparables.nominations, y=comparables.recompenses, mode="markers",
                                     name="Films comparables", marker=dict(color="#3b82f6", size=11, opacity=.85),
                                     text=comparables.titre,
                                     hovertemplate="%{text}<br>%{x} nominations<br>%{y} récompenses<extra></extra>"))
        courbe_film = courbe(STAMP, MODELE_DEFAUT, variables, annee, titre_film.strip())
        fig.add_trace(go.Scatter(x=courbe_film.nominations, y=courbe_film.prevision, mode="lines",
                                 name="Prévision du modèle", line=dict(color=OR, width=2, dash="dot"), hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=[nominations], y=[prev], mode="markers", name=nom_affiche,
                                 marker=dict(color=OR, size=24, symbol="star", line=dict(color="white", width=1.5)),
                                 hovertemplate=f"{nom_affiche}<br>%{{x}} nominations<br>%{{y:.1f}} récompenses prévues<extra></extra>"))
        fig.update_layout(title="Votre film parmi les films primés", xaxis_title="Nominations", yaxis_title="Récompenses",
                          xaxis_range=[0.3, 14.7])
        st.plotly_chart(style_fig(fig, 360), width="stretch", theme=None)

    st.write("")
    c = st.columns(3)
    if len(comparables):
        kpi(c[0], "Moyenne des comparables", virgule(comparables.recompenses.mean(), 1),
            f"{len(comparables)} films entre {max(1, nominations - ecart)} et {nominations + ecart} nominations", "bleu", "🎬")
        kpi(c[1], "Fourchette observée", f"{comparables.recompenses.min()} à {comparables.recompenses.max()}",
            "récompenses des films comparables", "violet", "↕️")
    else:
        kpi(c[0], "Moyenne des comparables", "-", "aucun film comparable", "bleu", "🎬")
        kpi(c[1], "Fourchette observée", "-", "élargir l'écart de nominations", "violet", "↕️")
    rang = int((data.recompenses > prev).sum()) + 1
    kpi(c[2], "Rang dans la base", f"{rang}ᵉ / {len(data) + 1}", "parmi les films primés 2010-2015", "or", "🏅")

    st.write("")
    j1, j2 = st.columns([2, 3], gap="large")
    j1.plotly_chart(jauge(prev, 0, int(data.recompenses.max()) + 1, "Récompenses prévues",
                          repere=float(comparables.recompenses.mean()) if len(comparables) else None, h=300),
                    width="stretch", theme=None)
    j1.caption("Arc : de 0 au record de la base. Trait orange : moyenne des films comparables.")
    with j2:
        section("Films comparables")
        if comparables.empty:
            st.info("Aucun film de la base n'a un nombre de nominations aussi proche. Élargissez l'écart accepté.")
        else:
            st.dataframe(comparables[["titre", "annee", "nominations", "recompenses", "best_picture"]].head(10),
                         hide_index=True, width="stretch", column_config={
                             "titre": "Film", "annee": st.column_config.NumberColumn("Année", format="%d"),
                             "nominations": "Nominations",
                             "recompenses": st.column_config.ProgressColumn("Récompenses", format="%d", min_value=0,
                                                                            max_value=int(data.recompenses.max())),
                             "best_picture": st.column_config.CheckboxColumn("Best Picture")})
            st.caption("Les films les plus proches en nombre de nominations, puis les plus primés.")
    section_variance(variables)


def section_variance(variables):
    st.write("")
    section("Décomposition de la variance")
    v1, v2 = st.columns([2, 3], gap="large")
    v1.multiselect("Variables du modèle", CANDIDATES, key="variables_modele",
                   format_func=lambda v: VARIABLES[v].label,
                   help="Le nombre de nominations et l'année sont toujours inclus.")
    v1.caption(f"Modèle : {MODELE_DEFAUT} · socle toujours inclus : "
               + ", ".join(VARIABLES[v].label.lower() for v in SOCLE))
    with st.spinner("Calcul de la décomposition de la variance..."):
        dv, attrs = decomposition(STAMP, MODELE_DEFAUT, variables)
    if attrs["R2_total"] <= 0:
        st.warning("Le modèle n'explique aucune part de la variance des récompenses (R² ≤ 0) : "
                   "la décomposition n'a pas de sens avec ces variables.")
        return
    m1, m2 = v2.columns(2)
    m1.metric("R² total en échantillon", virgule(attrs["R2_total"], 3))
    m2.metric("R² total hors échantillon", virgule(attrs["R2_total_cv"], 3) if "R2_total_cv" in attrs else "-")

    g1, g2 = st.columns(2)
    for col, champ, titre_g, couleur in [(g1, "part_pct", "Part de la variance expliquée (en échantillon)", OR),
                                         (g2, "part_pct_cv", "Part de la variance expliquée (hors échantillon)", "#3b82f6")]:
        t = dv.sort_values(champ)
        if t[champ].isna().all():
            col.info("Le R² hors échantillon est négatif ou nul : parts non calculables.")
            continue
        fig = px.bar(t, x=champ, y="label", orientation="h", text=champ, title=titre_g,
                     color_discrete_sequence=[couleur])
        fig.update_traces(texttemplate="%{text:.1f} %", textposition="outside")
        fig.update_layout(xaxis_title="Part du R² total (%)", yaxis_title="",
                          xaxis_range=[min(0, t[champ].min() * 1.3), max(100, t[champ].max()) * 1.2])
        col.plotly_chart(style_fig(fig, max(260, 70 * len(t) + 120)), width="stretch", theme=None)

    st.dataframe(dv[["label", "part_pct", "part_pct_cv"]], hide_index=True, width="stretch", column_config={
        "label": "Variable",
        "part_pct": st.column_config.NumberColumn("Part en échantillon", format="%.1f %%"),
        "part_pct_cv": st.column_config.NumberColumn("Part hors échantillon", format="%.1f %%")})
    with st.expander("Comment lire ce graphique"):
        st.markdown(
            "- **Part en échantillon** : part de la variance des récompenses expliquée par la variable "
            "dans les données.\n"
            "- **Part hors échantillon** : même calcul en validation croisée. Une valeur négative ou "
            "supérieure à 100 % signale une variable instable, qui généralise mal.\n"
            "- Les parts s'additionnent au R² total : c'est le partage de Shapley (méthode LMG), qui "
            "répartit équitablement la variance entre variables corrélées.\n"
            "- Pour la forêt aléatoire, nominations et nominations² sont indiscernables : elles se "
            "partagent la même contribution.")


def reinitialiser_filtres():
    st.session_state.f_annees = sorted(data.annee.unique())
    st.session_state.f_nominations = (int(data.nominations.min()), int(data.nominations.max()))
    st.session_state.f_recompenses = (int(data.recompenses.min()), int(data.recompenses.max()))


def page_donnees():
    titre("Données et collecte", "Films collectés avec Selenium sur une page dont le contenu se charge en AJAX")
    if "f_annees" not in st.session_state:
        reinitialiser_filtres()
    f1, f2, f3, f4 = st.columns([2, 1.4, 1.4, 1.4], vertical_alignment="bottom")
    f1.multiselect("Années", sorted(data.annee.unique()), key="f_annees")
    f2.slider("Nominations", int(data.nominations.min()), int(data.nominations.max()), key="f_nominations")
    f3.slider("Récompenses", int(data.recompenses.min()), int(data.recompenses.max()), key="f_recompenses")
    f4.button("Réinitialiser les filtres", on_click=reinitialiser_filtres, icon=":material/restart_alt:")
    vue = data[data.annee.isin(st.session_state.f_annees)
               & data.nominations.between(*st.session_state.f_nominations)
               & data.recompenses.between(*st.session_state.f_recompenses)]
    st.caption(f"**{len(vue)} films sur {len(data)}**")
    c = st.columns(4)
    kpi(c[0], "Films collectés", len(vue), f"{vue.annee.nunique()} années cliquées", "or", "🌐")
    kpi(c[1], "Doublons", int(vue.duplicated(subset=["titre", "annee"]).sum()), "couple titre et année", "vert", "🧹")
    kpi(c[2], "Incohérences", int((vue.recompenses > vue.nominations).sum()), "récompenses > nominations", "bleu", "✅")
    kpi(c[3], "Date de collecte", DATE_COLLECTE, "date enregistrée dans le CSV", "violet", "📅")
    st.write("")

    a, b = st.columns([1, 2], gap="large")
    with a:
        with st.container(border=True):
            section("Source et méthode")
            st.markdown(f"- Page : [scrapethissite.com · AJAX and Javascript]({URL_SOURCE})\n"
                        "- Les films d'une année n'apparaissent qu'après un clic sur l'année (requête AJAX)\n"
                        "- Selenium clique sur chaque année, attend le nouveau tableau, puis lit les lignes\n"
                        "- Variables : titre, année, nominations, récompenses, Best Picture\n"
                        f"- Best Picture : un lauréat par année ({int(data.best_picture.sum())} au total)")
        if not EN_LIGNE:
            with st.expander(":material/sync: Mettre à jour les données (nouvelle collecte)"):
                st.caption("Edge s'ouvre en arrière-plan et parcourt les six années. "
                           "Le modèle se réentraîne ensuite automatiquement sur les nouvelles données.")
                if st.button("Lancer la collecte", type="primary", icon=":material/play_arrow:"):
                    with st.spinner("Collecte en cours..."):
                        try:
                            from scraper_oscars import collecter
                            brut = collecter().drop_duplicates(subset=["titre", "annee"])
                            brut.to_csv(FICHIER, index=False, encoding="utf-8")
                            st.cache_data.clear()
                            st.success(f"{len(brut)} films collectés.")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Échec de la collecte : {e}")
    with b:
        recherche = st.text_input("Rechercher un film", "", placeholder="ex. : Gravity",
                                  help="Filtre le tableau sur le titre saisi.")
        t = vue if not recherche else vue[vue.titre.str.contains(recherche, case=False, na=False)]
        if t.empty:
            st.info("Aucun film ne correspond aux filtres.")
        else:
            st.dataframe(t[["titre", "annee", "nominations", "recompenses", "best_picture"]], hide_index=True,
                         width="stretch", height=420, column_config={
                             "titre": "Film", "annee": st.column_config.NumberColumn("Année", format="%d"),
                             "nominations": "Nominations", "recompenses": "Récompenses",
                             "best_picture": st.column_config.CheckboxColumn("Best Picture")})
        st.download_button("Télécharger les données (CSV)",
                           data.drop(columns="taux").to_csv(index=False).encode("utf-8"),
                           "oscars_films.csv", icon=":material/download:")


# ---------------------------------------------------------------- Navigation
PAGES = [
    ("accueil", page_accueil, "Accueil", ":material/home:"),
    ("analyse", page_analyse, "Nominations et récompenses", ":material/bar_chart:"),
    ("prevision", page_prevision, "Prévoir un film", ":material/trophy:"),
    ("donnees", page_donnees, "Données et collecte", ":material/database:"),
]
defaut = os.environ.get("OSCARS_PAGE", "accueil")
nav = st.navigation([st.Page(f, title=t, icon=i, url_path=k, default=(k == defaut)) for k, f, t, i in PAGES])
with st.sidebar:
    st.write("")
    st.markdown(f"""<div class="projet"><b>Projet Web Scraping · Groupe 3</b><br>ISSEA · ISE3 · filière DSM<br><br>
    Thème : prédiction du nombre de récompenses aux Oscars<br>
    Données : {len(data)} films, cérémonies {A_MIN} à {A_MAX}<br>
    Modèle : {MODELE_DEFAUT} (± {virgule(MAE)} récompense)</div>""", unsafe_allow_html=True)
nav.run()
