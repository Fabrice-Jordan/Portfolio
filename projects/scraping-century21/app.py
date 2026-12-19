"""Dashboard Streamlit – prédiction des prix immobiliers (Century 21, TP2 ISSEA).
Lancer :  streamlit run app.py   (le dossier sorties_c21/ doit être à côté de ce fichier)"""
import json
from pathlib import Path
import joblib, numpy as np, pandas as pd
import plotly.express as px
import streamlit as st

OUT = Path(__file__).parent / "sorties_c21"
FEATS = ["log_sqft", "beds", "baths", "has_unit", "zip", "city"]
st.set_page_config(page_title="Estimateur immobilier – Century 21", page_icon="🏠", layout="wide")


def build_pipeline(name):
    """Reconstruit le même pipeline que dans le notebook (utilisé si model.joblib est illisible)."""
    from sklearn.compose import ColumnTransformer
    from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor, RandomForestRegressor
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import Ridge
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import StandardScaler, TargetEncoder
    models = {"Ridge": Ridge(alpha=3.0),
              "RandomForest": RandomForestRegressor(n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1),
              "ExtraTrees": ExtraTreesRegressor(n_estimators=300, min_samples_leaf=3, random_state=42, n_jobs=-1),
              "HistGB": HistGradientBoostingRegressor(max_iter=250, learning_rate=0.05, max_depth=4, min_samples_leaf=15, random_state=42)}
    prep = ColumnTransformer([("num", Pipeline([("imp", SimpleImputer(strategy="median"))]), FEATS[:4]),
                              ("cat", TargetEncoder(target_type="continuous", smooth="auto", cv=5), FEATS[4:])])
    return Pipeline([("prep", prep), ("scale", StandardScaler()), ("model", models.get(name, models["HistGB"]))])


@st.cache_data
def load_tables():
    meta_path, csv_path = OUT / "meta.json", OUT / "annonces_nettoye.csv"
    if not (meta_path.exists() and csv_path.exists()):
        st.error("Fichiers introuvables : exécutez d'abord le notebook (scraping + entraînement) pour créer sorties_c21/.")
        st.stop()
    meta = json.loads(meta_path.read_text())
    data = pd.read_csv(csv_path, dtype={"zip": str})
    if "has_unit" not in data or "log_sqft" not in data:
        st.error("Ces fichiers viennent d'une ancienne version du notebook : relancez-le en entier pour les régénérer.")
        st.stop()
    return meta, data


@st.cache_resource
def load_model(name):
    """Charge model_<nom>.joblib ; sinon (fichier absent/illisible) ré-entraîne le modèle depuis le CSV."""
    meta, data = load_tables()
    for path in (OUT / f"model_{name}.joblib", OUT / "model.joblib" if name == meta["model"] else None):
        if path is not None and path.exists():
            try:
                return joblib.load(path)
            except Exception:                            # versions numpy/sklearn différentes entre notebook et venv
                break
    return build_pipeline(name).fit(data[FEATS], np.log(data.price / data.sqft))


meta, data = load_tables()
MODELS = list(meta.get("models", {meta["model"]: {}}))
PERF = meta.get("models", {})
data["ppsf"] = data.price / data.sqft
ACCENT, ACCENT2, GREY = "#0E7C86", "#E4A11B", "#9AA5B1"

# ---------- Style ----------
st.markdown(f"""
<style>
.block-container {{padding-top: 1.6rem; max-width: 1250px;}}
.hero {{background: linear-gradient(120deg, {ACCENT} 0%, #115E67 55%, #0B3C49 100%); color: #fff; padding: 26px 30px;
        border-radius: 16px; margin-bottom: 18px;}}
.hero h1 {{margin: 0 0 4px 0; font-size: 1.9rem; color: #fff;}}
.hero p {{margin: 0; opacity: .88; font-size: .98rem;}}
.kpi {{min-height: 128px; background: rgba(128,128,128,.09); border: 1px solid rgba(128,128,128,.22); border-radius: 14px; padding: 14px 16px; height: 100%;}}
.kpi .lab {{font-size: .78rem; text-transform: uppercase; letter-spacing: .04em; opacity: .7;}}
.kpi .val {{font-size: 1.65rem; font-weight: 700; line-height: 1.25;}}
.kpi .sub {{font-size: .82rem; opacity: .75;}}
.kpi.main {{background: {ACCENT}22; border-color: {ACCENT}88;}}
.pill {{display:inline-block; padding: 5px 12px; border-radius: 999px; font-weight: 600; font-size: .88rem;}}
.pill.good {{background:#1E9E5A22; color:#1E9E5A; border:1px solid #1E9E5A66;}}
.pill.warn {{background:#E4A11B22; color:#C98A0C; border:1px solid #E4A11B66;}}
.pill.bad  {{background:#D6455D22; color:#D6455D; border:1px solid #D6455D66;}}
.note {{font-size: .82rem; opacity: .72;}}
button[data-baseweb="tab"] {{font-size: 1rem; font-weight: 600;}}
</style>""", unsafe_allow_html=True)

def kpi(label, value, sub="", main=False):
    return f'<div class="kpi{" main" if main else ""}"><div class="lab">{label}</div><div class="val">{value}</div><div class="sub">{sub}</div></div>'

def usd(x): return f"${x:,.0f}"

st.markdown(f"""<div class="hero"><h1>🏠 Estimateur immobilier par quartier</h1>
<p>{len(MODELS)} modèles entraînés sur {meta['n']} annonces Century 21 · meilleur en validation : <b>{meta['model']}</b> · quartier = code postal</p></div>""", unsafe_allow_html=True)

# ---------- Saisie ----------
with st.sidebar:
    st.header("🤖 Modèle")
    model_name = st.selectbox("Modèle de prédiction", MODELS, index=MODELS.index(meta["model"]) if meta["model"] in MODELS else 0,
                              format_func=lambda m: f"{m} ★" if m == meta["model"] else m,
                              help="★ = meilleur modèle en validation croisée. Changez de modèle pour comparer les estimations.")
    if model_name in PERF:
        st.caption(f"Test : erreur moyenne {PERF[model_name]['mape']} % · MAE ${PERF[model_name]['mae']:,}")
    st.header("🔎 Le bien recherché")
    city = st.selectbox("Ville", sorted(meta["quartiers"]))
    zip_ = st.selectbox("Quartier (code postal)", meta["quartiers"][city])
    kind = st.radio("Type de bien", ["Maison", "Appartement / condo"], horizontal=True)
    lo, hi = meta["sqft_range"]
    sqft = st.slider("Surface (sqft)", lo, hi, int(np.clip(1800, lo, hi)), step=50)
    st.caption(f"≈ {sqft * 0.0929:,.0f} m²")
    beds = st.number_input("Chambres", min_value=1, max_value=10, value=3, step=1)
    baths = st.number_input("Salles de bain", min_value=1, max_value=10, value=2, step=1)
    st.divider()
    asking = st.number_input("Prix demandé d'une annonce à tester ($, facultatif)", min_value=0, value=0, step=10000,
                             help="Saisissez le prix d'une annonce pour savoir si elle est chère ou bon marché selon le modèle.")

row = pd.DataFrame([dict(log_sqft=np.log(sqft), beds=beds, baths=baths, has_unit=int(kind != "Maison"), city=city, zip=zip_)])
model = load_model(model_name)
price = float(sqft * np.exp(model.predict(row[FEATS]))[0])      # le modèle prédit le log du prix au pi²
err = PERF.get(model_name, {}).get("mape", meta.get("mape_test", 25)) / 100
low, high = price * (1 - err), price * (1 + err)

city_df = data[data.city == city]
sub = city_df[city_df.zip == zip_]
type_df = city_df[city_df.has_unit == int(kind != "Maison")]
pct_zip = (sub.ppsf < price / sqft).mean() * 100 if len(sub) >= 3 else None

tab1, tab2, tab3, tab4 = st.tabs(["📊 Estimation", "🏘️ Annonces comparables", "📍 Quartiers de la ville", "💰 Louer ou acheter ?"])

# =====================================================================  TAB 1
with tab1:
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(kpi("Prix estimé", usd(price), f"{model_name} · {kind.lower()} · {sqft:,} sqft", main=True), unsafe_allow_html=True)
    c2.markdown(kpi("Fourchette probable", f'<span style="font-size:1.25rem">{usd(low)} – {usd(high)}</span>', f"± {err*100:.0f} % (erreur moyenne de {model_name})"), unsafe_allow_html=True)
    c3.markdown(kpi("Prix au pi²", usd(price / sqft), f"médiane du quartier : {usd(sub.ppsf.median()) if len(sub) else 'n/d'}"), unsafe_allow_html=True)
    c4.markdown(kpi("Prix médian de la ville", usd(city_df.price.median()), f"{len(city_df)} annonces à {city}"), unsafe_allow_html=True)

    if asking > 0:
        diff = (asking - price) / price * 100
        if abs(diff) <= err * 100:
            cls, msg = "good", f"Prix demandé cohérent avec l'estimation ({diff:+.0f} %)"
        elif diff > 0:
            cls, msg = "bad", f"Prix demandé {diff:.0f} % au-dessus de l'estimation : à négocier ou à comparer"
        else:
            cls, msg = "warn", f"Prix demandé {abs(diff):.0f} % sous l'estimation : bonne affaire possible, vérifiez l'état du bien"
        st.markdown(f'<br><span class="pill {cls}">{msg}</span>', unsafe_allow_html=True)
    if pct_zip is not None:
        st.markdown(f'<p class="note">Ce bien se situe au <b>{pct_zip:.0f}ᵉ centile</b> du prix au pi² dans le quartier {zip_} ({len(sub)} annonces).</p>', unsafe_allow_html=True)
    if len(sub) < 5:
        st.warning(f"Seulement {len(sub)} annonce(s) dans le quartier {zip_} : l'estimation s'appuie surtout sur la ville, elle est moins fiable.")

    if len(MODELS) > 1:
        with st.expander("🤖 Comparer les modèles pour ce bien", expanded=False):
            cmp_rows = []
            for m_ in MODELS:
                p_ = float(sqft * np.exp(load_model(m_).predict(row[FEATS]))[0])
                cmp_rows.append({"Modèle": m_ + (" ★" if m_ == meta["model"] else ""), "Prix estimé": p_,
                                 "Erreur moyenne (test)": PERF.get(m_, {}).get("mape"), "MAE test ($)": PERF.get(m_, {}).get("mae"),
                                 "R² (log)": PERF.get(m_, {}).get("r2")})
            cmp_df = pd.DataFrame(cmp_rows)
            figm = px.bar(cmp_df, x="Modèle", y="Prix estimé", text=cmp_df["Prix estimé"].map(usd), color_discrete_sequence=[ACCENT])
            figm.update_layout(margin=dict(t=10, b=10), yaxis_title="Prix estimé ($)")
            st.plotly_chart(figm, width="stretch")
            st.dataframe(cmp_df, hide_index=True, width="stretch", column_config={
                "Prix estimé": st.column_config.NumberColumn(format="$%d"), "Erreur moyenne (test)": st.column_config.NumberColumn(format="%.1f %%"),
                "MAE test ($)": st.column_config.NumberColumn(format="$%d")})
            st.caption(f"Écart entre les modèles : {usd(cmp_df['Prix estimé'].min())} – {usd(cmp_df['Prix estimé'].max())}. Un grand écart signale une estimation incertaine.")

    left, right = st.columns(2)
    bins = [0, 1000, 1500, 2000, 3000, 1e9]
    labels = ["< 1 000", "1 000–1 500", "1 500–2 000", "2 000–3 000", "> 3 000"]
    def by_size(d, name):
        g = d.assign(tranche=pd.cut(d.sqft, bins, labels=labels)).groupby("tranche", observed=False).price.agg(["median", "count"]).reset_index()
        g["groupe"] = name; g["median"] = g["median"].astype(float)
        return g
    with left:
        st.subheader("Prix médian selon le quartier et la surface")
        chart = pd.concat([by_size(sub, f"Quartier {zip_}"), by_size(city_df, f"Ville : {city}")])
        fig = px.bar(chart, x="tranche", y="median", color="groupe", barmode="group", hover_data={"count": True},
                     color_discrete_sequence=[ACCENT, GREY], labels={"tranche": "Surface (sqft)", "median": "Prix médian ($)", "groupe": ""})
        cur = labels[int(np.searchsorted(bins, sqft, side="right") - 1)]
        fig.add_vline(x=labels.index(cur), line_dash="dot", line_color=ACCENT2, annotation_text="votre surface")
        fig.update_layout(legend=dict(orientation="h", y=-0.25), margin=dict(t=20, b=10))
        st.plotly_chart(fig, width="stretch")
        st.caption("Survolez une barre pour voir le nombre d'annonces : peu d'annonces = barre peu fiable.")
    with right:
        st.subheader("Où se place votre estimation ?")
        pts = city_df.assign(groupe=np.where(city_df.zip == zip_, f"Quartier {zip_}", "Autres quartiers"))
        fig2 = px.scatter(pts, x="sqft", y="price", color="groupe", opacity=0.65,
                          color_discrete_map={f"Quartier {zip_}": ACCENT, "Autres quartiers": GREY},
                          labels={"sqft": "Surface (sqft)", "price": "Prix ($)", "groupe": ""})
        fig2.add_scatter(x=[sqft, sqft], y=[low, high], mode="lines", line=dict(color=ACCENT2, width=4), name="Fourchette", showlegend=True)
        fig2.add_scatter(x=[sqft], y=[price], mode="markers", marker=dict(size=17, color=ACCENT2, symbol="star", line=dict(width=1, color="#fff")), name="Estimation")
        fig2.update_layout(legend=dict(orientation="h", y=-0.25), margin=dict(t=20, b=10))
        st.plotly_chart(fig2, width="stretch")

# =====================================================================  TAB 2
with tab2:
    st.subheader("Annonces les plus proches de votre recherche")
    d = city_df.copy()
    d["score"] = (np.abs(np.log(d.sqft / sqft)) + 0.3 * np.abs(d.beds.fillna(beds) - beds)
                  + (d.has_unit != int(kind != "Maison")) * 1.0 + (d.zip != zip_) * 0.5)
    comps = d.sort_values("score").head(12)
    show = comps.assign(Type=np.where(comps.has_unit == 1, "Appart./condo", "Maison"))[
        ["address", "zip", "Type", "price", "beds", "baths", "sqft", "ppsf", "url"]]
    st.dataframe(show, hide_index=True, width="stretch", column_config={
        "address": "Adresse", "zip": "Quartier", "price": st.column_config.NumberColumn("Prix", format="$%d"),
        "beds": "Ch.", "baths": "SdB", "sqft": st.column_config.NumberColumn("Surface (sqft)", format="%d"),
        "ppsf": st.column_config.NumberColumn("$/pi²", format="$%d"), "url": st.column_config.LinkColumn("Annonce", display_text="Voir ↗")})
    cmp = comps.price
    st.markdown(f'<p class="note">Prix de ces {len(comps)} annonces : de {usd(cmp.min())} à {usd(cmp.max())}, médiane {usd(cmp.median())}. '
                f'Votre estimation : {usd(price)}.</p>', unsafe_allow_html=True)
    st.download_button("⬇️ Télécharger ces annonces (CSV)", show.to_csv(index=False).encode("utf-8"), "annonces_comparables.csv", "text/csv")

# =====================================================================  TAB 3
with tab3:
    st.subheader(f"Quartiers de {city} : où est-ce abordable ?")
    q = city_df.groupby("zip").agg(annonces=("price", "size"), prix_median=("price", "median"), ppsf_median=("ppsf", "median"),
                                   surface_mediane=("sqft", "median")).reset_index()
    q["fiable"] = np.where(q.annonces >= 5, "✅", "⚠️ peu d'annonces")
    q = q.sort_values("ppsf_median")
    fig3 = px.bar(q, x="zip", y="ppsf_median", hover_data=["annonces", "prix_median"], category_orders={"zip": q.zip.tolist()},
                  labels={"zip": "Code postal", "ppsf_median": "Prix médian au pi² ($)"})
    fig3.update_traces(marker_color=[ACCENT2 if z == zip_ else ACCENT for z in q.zip])
    fig3.update_xaxes(type="category"); fig3.update_layout(margin=dict(t=10, b=10))
    st.plotly_chart(fig3, width="stretch")
    st.caption("Du moins cher (gauche) au plus cher (droite) · votre quartier en doré.")
    st.dataframe(q, hide_index=True, width="stretch", column_config={
        "zip": "Quartier", "annonces": "Annonces", "prix_median": st.column_config.NumberColumn("Prix médian", format="$%d"),
        "ppsf_median": st.column_config.NumberColumn("$/pi² médian", format="$%d"),
        "surface_mediane": st.column_config.NumberColumn("Surface médiane", format="%d sqft"), "fiable": "Fiabilité"})

# =====================================================================  TAB 4
with tab4:
    st.subheader("Louer ou acheter ? Comparez le coût mensuel")
    st.markdown('<p class="note">Les données sont des <b>prix de vente</b> : l\'application ne connaît pas les loyers. Saisissez le loyer réel '
                'que vous visez ; la valeur de départ n\'est qu\'une hypothèse (4 % du prix par an). Tous les paramètres sont modifiables.</p>', unsafe_allow_html=True)
    a, b, c = st.columns(3)
    with a:
        target_price = st.number_input("Prix d'achat étudié ($)", min_value=50_000, value=int(round(price, -3)), step=10_000)
        down = st.slider("Apport (%)", 0, 50, 20)
        rent = st.number_input("Loyer mensuel à comparer ($)", min_value=0, value=int(round(price * 0.04 / 12, -1)), step=50)
    with b:
        rate = st.slider("Taux du prêt (% / an)", 2.0, 10.0, 6.5, 0.1)
        years = st.select_slider("Durée du prêt (ans)", [10, 15, 20, 30], value=30)
        tax = st.slider("Taxe foncière (% du prix / an)", 0.0, 3.0, 1.1, 0.1)
    with c:
        ins = st.slider("Assurance habitation (% / an)", 0.0, 1.5, 0.35, 0.05)
        maint = st.slider("Entretien (% du prix / an)", 0.0, 3.0, 1.0, 0.1)
        hoa = st.number_input("Charges de copropriété ($/mois)", min_value=0, value=0 if kind == "Maison" else 400, step=50)

    r, n = rate / 100 / 12, years * 12
    loan = target_price * (1 - down / 100)
    pi = loan * (r / (1 - (1 + r) ** -n)) if r > 0 else loan / n
    parts = {"Remboursement du prêt": pi, "Taxe foncière": target_price * tax / 100 / 12, "Assurance": target_price * ins / 100 / 12,
             "Entretien": target_price * maint / 100 / 12, "Charges de copropriété": float(hoa)}
    own = sum(parts.values())
    cash_needed = target_price * down / 100 + target_price * 0.03          # apport + ~3 % de frais d'acquisition
    ptr = target_price / (rent * 12) if rent > 0 else None

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(kpi("Coût mensuel d'un achat", usd(own), "prêt + taxes + assurance + entretien", main=True), unsafe_allow_html=True)
    k2.markdown(kpi("Loyer comparé", usd(rent), f"écart : {usd(own - rent)} / mois" if rent else ""), unsafe_allow_html=True)
    k3.markdown(kpi("Revenu mensuel conseillé", usd((pi + parts['Taxe foncière'] + parts['Assurance'] + hoa) / 0.28),
                    "logement ≤ 28 % du revenu brut"), unsafe_allow_html=True)
    k4.markdown(kpi("Cash à prévoir", usd(cash_needed), f"apport {down} % + ~3 % de frais"), unsafe_allow_html=True)

    if ptr:
        if ptr < 15:   cls, msg = "good", f"Ratio prix/loyer annuel = {ptr:.1f} : acheter est généralement avantageux"
        elif ptr <= 20: cls, msg = "warn", f"Ratio prix/loyer annuel = {ptr:.1f} : zone intermédiaire, dépend de votre durée de séjour"
        else:           cls, msg = "bad", f"Ratio prix/loyer annuel = {ptr:.1f} : louer est généralement plus économique à court terme"
        st.markdown(f'<br><span class="pill {cls}">{msg}</span>', unsafe_allow_html=True)
        st.caption("Règle empirique : < 15 acheter, 15–20 selon la situation, > 20 louer. Ne tient pas compte de l'évolution des prix ni de la hausse des loyers.")

    cl, cr = st.columns([3, 2])
    with cl:
        comp = pd.DataFrame({"Poste": list(parts), "Mensualité": list(parts.values())})
        figp = px.bar(comp, x="Mensualité", y="Poste", orientation="h", color_discrete_sequence=[ACCENT],
                      labels={"Mensualité": "$ / mois"}, text=comp.Mensualité.map(usd))
        if rent: figp.add_vline(x=rent, line_dash="dash", line_color=ACCENT2, annotation_text="loyer")
        figp.update_layout(margin=dict(t=10, b=10), yaxis=dict(autorange="reversed"))
        st.plotly_chart(figp, width="stretch")
    with cr:
        st.markdown("**Quel prix puis-je viser ?**")
        budget = st.number_input("Budget logement mensuel ($)", min_value=500, value=int(max(500, round(own, -2))), step=100)
        f = (1 - down / 100) * (r / (1 - (1 + r) ** -n) if r > 0 else 1 / n) + (tax + ins + maint) / 100 / 12
        affordable = max(0.0, (budget - hoa) / f)
        st.markdown(kpi("Prix d'achat maximal", usd(affordable), f"avec {down} % d'apport, taux {rate:.1f} %"), unsafe_allow_html=True)
        n_ok = int((city_df.price <= affordable).sum())
        st.markdown(f'<p class="note">{n_ok} des {len(city_df)} annonces de {city} ({n_ok / max(len(city_df), 1) * 100:.0f} %) sont à ce prix ou moins.</p>', unsafe_allow_html=True)

st.divider()
st.caption("Estimations indicatives issues d'un modèle statistique sur des prix demandés d'annonces actives (Century 21). "
           "Elles ne remplacent ni une expertise immobilière ni un conseil financier.")
