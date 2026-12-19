"""
modeling.py - Projet 3 : prédiction du nombre de récompenses aux Oscars
========================================================================

Données : oscars_brut.csv (scrapethissite.com/pages/ajax-javascript/), 87 films.

Constat de départ : la page ne liste que des films ayant obtenu AU MOINS UNE
récompense (awards >= 1). La cible est un comptage tronqué en zéro : on utilise donc
des GLM à zéros tronqués (Poisson et binomiale négative). Les prévisions valent
« pour un film qui gagne au moins un prix », plafonnées à awards <= nominations.
"Best Picture" est exclu des variables : il n'est connu qu'après la cérémonie.

PLAN DU FICHIER
  1. Configuration
  2. Catalogue des variables      (VARIABLES, SOCLE, construire_variables)
  3. Données                      (charger_donnees)
  4. Modèles                      (ZeroTruncGLM, ..., registre MODELES, BASELINES)
  5. Évaluation                   (evaluer_cv : validation croisée répétée + bootstrap du MAE)
  6. Test d'ajout d'une variable  (tester_ajout_variable)
  7. Décomposition de la variance (decomposer_variance : Shapley sur le R²)
  8. Coefficients bootstrap       (coefficients_bootstrap, GLM tronqués)
  9. Modèle entraîné + prédiction (entrainer -> ModeleEntraine.predire)  <- utilisé par app.py
 10. EDA et ligne de commande     (python modeling.py --help)

UTILISATION DANS STREAMLIT
    from modeling import (charger_donnees, VARIABLES, SOCLE, MODELES,
                          entrainer, decomposer_variance)
    df = charger_donnees("oscars_brut.csv")
    m = entrainer(df, "ZT-Poisson", SOCLE + ["nom_carre"])
    res = m.predire(annee=2015, nominations=8)
    dv = decomposer_variance(df, "ZT-Poisson", SOCLE + ["nom_carre"])
"""
from __future__ import annotations

import argparse
import warnings
from dataclasses import dataclass
from itertools import combinations
from math import factorial
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import gammaln
from scipy.stats import chi2, nbinom, poisson
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import PoissonRegressor
from sklearn.model_selection import GridSearchCV, KFold, RepeatedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore", category=RuntimeWarning)


# =============================================================================
# 1. CONFIGURATION
# =============================================================================
SEED = 42
ANNEE_REF = 2012          # année centrée : annee_c = year - 2012
KMAX = 80                 # borne de la grille pour les lois tronquées
COLONNES_REQUISES = {"year", "title", "nominations", "awards"}


# =============================================================================
# 2. CATALOGUE DES VARIABLES
# =============================================================================
@dataclass(frozen=True)
class Variable:
    nom: str                                   # identifiant (colonne du design)
    label: str                                 # libellé affiché dans l'app
    groupe: str                                # "socle" | "forme" | "titre"
    construire: Callable[[pd.DataFrame], pd.Series]
    besoin_titre: bool = False                 # True : nécessite le titre du film


def _titre(d):
    return d["title"].astype(str)


VARIABLES: dict[str, Variable] = {v.nom: v for v in [
    # -- socle (obligatoire) ---------------------------------------------------
    Variable("nominations", "Nombre de nominations", "socle",
             lambda d: d["nominations"].astype(float)),
    Variable("annee_c", "Année (centrée sur 2012)", "socle",
             lambda d: (d["year"] - ANNEE_REF).astype(float)),
    # -- formes fonctionnelles -------------------------------------------------
    Variable("nom_carre", "Nominations² (non-linéarité)", "forme",
             lambda d: d["nominations"].astype(float) ** 2 / 100),
    Variable("nom_x_annee", "Nominations × année (interaction)", "forme",
             lambda d: d["nominations"].astype(float) * (d["year"] - ANNEE_REF) / 10),
    # -- variables dérivées du titre (connues avant la cérémonie) --------------
    Variable("n_mots", "Nombre de mots du titre", "titre",
             lambda d: _titre(d).str.split().str.len().astype(float), True),
    Variable("n_car", "Longueur du titre (caractères)", "titre",
             lambda d: _titre(d).str.len() / 10, True),
    Variable("sous_titre", "Sous-titre ou suite (':' ou '-')", "titre",
             lambda d: _titre(d).str.contains(r"[:\-–]").astype(float), True),
    Variable("commence_the", "Titre commençant par 'The'", "titre",
             lambda d: _titre(d).str.match(r"(?i)^the\b").astype(float), True),
    Variable("a_chiffre", "Chiffre dans le titre", "titre",
             lambda d: _titre(d).str.contains(r"\d").astype(float), True),
]}

SOCLE = ["nominations", "annee_c"]                 # toujours présentes dans tout modèle
CANDIDATES = [n for n in VARIABLES if n not in SOCLE]


def valider_variables(variables) -> list[str]:
    """Vérifie la liste, ajoute le socle s'il manque, renvoie la liste ordonnée sans doublon."""
    inconnues = [v for v in variables if v not in VARIABLES]
    if inconnues:
        raise ValueError(f"Variables inconnues : {inconnues}. Disponibles : {list(VARIABLES)}")
    return SOCLE + [v for v in dict.fromkeys(variables) if v not in SOCLE]


def construire_variables(df: pd.DataFrame) -> pd.DataFrame:
    """Ajoute au DataFrame toutes les variables du catalogue (copie)."""
    out = df.copy()
    for v in VARIABLES.values():
        out[v.nom] = v.construire(df)
    return out


# =============================================================================
# 3. DONNÉES
# =============================================================================
def charger_donnees(path) -> pd.DataFrame:
    df = pd.read_csv(path)
    manquantes = COLONNES_REQUISES - set(df.columns)
    if manquantes:
        raise ValueError(f"Colonnes manquantes dans {path} : {sorted(manquantes)}")
    return df.drop_duplicates(subset=["year", "title"]).reset_index(drop=True)


# =============================================================================
# 4. MODÈLES
# =============================================================================
# Interface commune : fit(X: DataFrame, y) -> self ; predict(X) -> moyennes.
# Optionnel : predict_median(X), predict_oob() (forêt).
class ZeroTruncGLM:
    """GLM à zéros tronqués (lien log) : famille 'poisson' ou 'nb' (binomiale négative NB2)."""

    def __init__(self, family="poisson"):
        self.family = family

    @staticmethod
    def _design(X):
        return np.column_stack([np.ones(len(X)), np.asarray(X, float)])

    def _unpack(self, theta, Xm):
        p = Xm.shape[1]
        mu = np.exp(np.clip(Xm @ theta[:p], -10, 4))
        alpha = np.exp(np.clip(theta[p], -12, 5)) if self.family == "nb" else None
        return mu, alpha

    def _loglik_i(self, y, mu, alpha):
        if self.family == "poisson":
            ll = y * np.log(mu) - mu - gammaln(y + 1)
            log_p_pos = np.log(-np.expm1(-mu))
        else:
            n = 1.0 / alpha
            log_q = np.log(n / (n + mu))
            ll = (gammaln(y + n) - gammaln(n) - gammaln(y + 1)
                  + n * log_q + y * np.log(mu / (n + mu)))
            log_p_pos = np.log(-np.expm1(n * log_q))
        return ll - log_p_pos

    def fit(self, X, y):
        Xm = self._design(X)
        y = np.asarray(y, float)
        theta0 = np.zeros(Xm.shape[1] + (self.family == "nb"))
        theta0[0] = np.log(max(y.mean() - 0.5, 0.2))
        if self.family == "nb":
            theta0[-1] = np.log(0.5)

        def nll(th):
            mu, a = self._unpack(th, Xm)
            return -self._loglik_i(y, mu, a).sum()

        res = minimize(nll, theta0, method="L-BFGS-B")
        self.theta_, self.loglik_ = res.x, -res.fun
        self.n_params_ = len(res.x)
        self.aic_ = 2 * self.n_params_ - 2 * self.loglik_
        self.colonnes_ = list(X.columns)
        return self

    def pmf_grid(self, X, theta=None):
        """pmf tronquée (1 <= k <= nominations) pour k = 1..KMAX ; matrice (n, KMAX)."""
        Xm = self._design(X)
        mu, alpha = self._unpack(self.theta_ if theta is None else theta, Xm)
        k = np.arange(1, KMAX + 1)[None, :]
        mu = mu[:, None]
        if self.family == "poisson":
            pmf = poisson.pmf(k, mu) / (-np.expm1(-mu))
        else:
            n = 1.0 / alpha
            p = n / (n + mu)
            pmf = nbinom.pmf(k, n, p) / (1 - p ** n)
        if "nominations" in X.columns:            # plafond : awards <= nominations
            pmf = pmf * (k <= X["nominations"].to_numpy(float)[:, None])
        return pmf / pmf.sum(axis=1, keepdims=True)

    def predict(self, X):
        return self.pmf_grid(X) @ np.arange(1, KMAX + 1)

    def predict_median(self, X):
        cdf = np.cumsum(self.pmf_grid(X), axis=1)
        return (cdf >= 0.5).argmax(axis=1) + 1.0


class PoissonPenalise:
    """PoissonRegressor régularisé sur (awards - 1) ; alpha choisi par CV interne."""

    def __init__(self, alphas=(1e-3, 1e-2, 1e-1, 1.0)):
        self.alphas = alphas

    def fit(self, X, y):
        pipe = make_pipeline(StandardScaler(), PoissonRegressor(max_iter=2000))
        gs = GridSearchCV(pipe, {"poissonregressor__alpha": list(self.alphas)},
                          cv=KFold(5, shuffle=True, random_state=SEED),
                          scoring="neg_mean_poisson_deviance")
        gs.fit(X, np.asarray(y, float) - 1.0)
        self.m_ = gs.best_estimator_
        self.alpha_ = gs.best_params_["poissonregressor__alpha"]
        return self

    def predict(self, X):
        return self.m_.predict(X) + 1.0


class ForetBridee:
    """Random Forest volontairement bridé (profondeur 3, feuilles >= 5) pour 87 lignes."""

    def __init__(self, n_estimators=300):
        self.n_estimators = n_estimators

    def fit(self, X, y):
        self.m_ = RandomForestRegressor(
            n_estimators=self.n_estimators, max_depth=3, min_samples_leaf=5,
            oob_score=True, random_state=SEED, n_jobs=-1).fit(X, y)
        self.y_moyen_ = float(np.mean(y))
        return self

    def predict(self, X):
        return self.m_.predict(X)

    def predict_oob(self):
        return np.nan_to_num(self.m_.oob_prediction_, nan=self.y_moyen_)


class Constante:
    """Baseline : prédit toujours 1, ou la moyenne de l'échantillon."""

    def __init__(self, strategie="moyenne"):
        self.strategie = strategie

    def fit(self, X, y):
        self.c_ = 1.0 if self.strategie == "un" else float(np.mean(y))
        return self

    def predict(self, X):
        return np.full(len(X), self.c_)

    def predict_median(self, X):
        return self.predict(X) if self.strategie == "un" else None


class RatioNominations:
    """Baseline : taux global récompenses/nominations x nominations."""

    def fit(self, X, y):
        self.taux_ = float(np.sum(y) / X["nominations"].sum())
        return self

    def predict(self, X):
        return self.taux_ * X["nominations"].to_numpy(float)


@dataclass(frozen=True)
class ModeleDef:
    nom: str
    fabrique: Callable            # fabrique(rapide=False) -> objet non ajusté
    intervalle: bool              # intervalle de prédiction disponible ?
    description: str
    oob: bool = False             # True : prévisions hors-échantillon natives (out-of-bag)


MODELES: dict[str, ModeleDef] = {m.nom: m for m in [
    ModeleDef("ZT-Poisson", lambda rapide=False: ZeroTruncGLM("poisson"), True,
              "Poisson à zéros tronqués : modèle de référence, interprétable, avec intervalle."),
    ModeleDef("ZT-NegBin", lambda rapide=False: ZeroTruncGLM("nb"), True,
              "Binomiale négative tronquée : utile si sur-dispersion."),
    ModeleDef("Poisson pénalisé", lambda rapide=False: PoissonPenalise(), False,
              "PoissonRegressor (scikit-learn) régularisé sur awards-1."),
    ModeleDef("Random Forest", lambda rapide=False: ForetBridee(100 if rapide else 300), False,
              "Forêt aléatoire bridée : non paramétrique, sans intervalle.", oob=True),
]}

BASELINES: dict[str, Callable] = {      # repères de comparaison, pas des modèles à proposer
    "Base : toujours 1": lambda: Constante("un"),
    "Base : moyenne": lambda: Constante("moyenne"),
    "Base : taux x nominations": RatioNominations,
}


def _borner(pred, nominations):
    """Une prévision est comprise entre 1 et le nombre de nominations."""
    return np.clip(np.asarray(pred, float), 1.0, np.asarray(nominations, float))


# =============================================================================
# 5. ÉVALUATION : validation croisée répétée + bootstrap du MAE
# =============================================================================
def _ic_bootstrap(valeurs, B=2000, seed=SEED):
    """IC95 % (percentile) de la moyenne d'un vecteur, en rééchantillonnant les films."""
    rng = np.random.default_rng(seed)
    v = np.asarray(valeurs, float)
    n = len(v)
    moy = np.array([v[rng.integers(0, n, n)].mean() for _ in range(B)])
    return tuple(np.percentile(moy, [2.5, 97.5]))


def _erreurs_cv(d, y, fabrique, cols, rkf, n_repeats, n_splits):
    """Erreurs absolues hors-échantillon, matrices (répétitions, films) pour moyenne/médiane."""
    n = len(d)
    moy = np.full((n_repeats, n), np.nan)
    med = np.full((n_repeats, n), np.nan)
    for i, (tr, te) in enumerate(rkf.split(d)):
        r = i // n_splits
        m = fabrique().fit(d.iloc[tr][cols], y[tr])
        nom = d.iloc[te]["nominations"].to_numpy(float)
        moy[r, te] = np.abs(y[te] - _borner(m.predict(d.iloc[te][cols]), nom))
        if hasattr(m, "predict_median"):
            pm = m.predict_median(d.iloc[te][cols])
            if pm is not None:
                med[r, te] = np.abs(y[te] - pm)
    return moy, med


def evaluer_cv(df, configs: dict, avec_baselines=True, n_splits=5, n_repeats=10) -> pd.DataFrame:
    """
    configs : {étiquette: (nom_du_modèle, liste_de_variables)}.
    Renvoie un DataFrame : MAE moyen sur les répétitions + IC95 % bootstrap (sur les films),
    pour la prévision moyenne (mae_moy) et, si disponible, médiane (mae_med).
    """
    d = construire_variables(df)
    y = d["awards"].to_numpy(float)
    rkf = RepeatedKFold(n_splits=n_splits, n_repeats=n_repeats, random_state=SEED)

    taches = {k: (MODELES[m].fabrique, valider_variables(v)) for k, (m, v) in configs.items()}
    if avec_baselines:
        taches.update({k: (f, SOCLE) for k, f in BASELINES.items()})

    lignes = []
    for etiquette, (fab, cols) in taches.items():
        moy, med = _erreurs_cv(d, y, fab, cols, rkf, n_repeats, n_splits)
        ligne = {"modele": etiquette, "variables": "+".join(cols)}
        for suf, e in (("moy", moy), ("med", med)):
            if np.isnan(e).all():
                ligne.update({f"mae_{suf}": np.nan, f"mae_{suf}_bas": np.nan,
                              f"mae_{suf}_haut": np.nan})
                continue
            lo, hi = _ic_bootstrap(e.mean(axis=0))
            ligne.update({f"mae_{suf}": e.mean(axis=1).mean(),
                          f"mae_{suf}_bas": lo, f"mae_{suf}_haut": hi})
        lignes.append(ligne)
    return pd.DataFrame(lignes)


def formater_cv(tab: pd.DataFrame) -> pd.DataFrame:
    """Version lisible : 'MAE [IC95 %]'."""
    def f(r, s):
        if np.isnan(r[f"mae_{s}"]):
            return "—"
        return f"{r[f'mae_{s}']:.3f} [{r[f'mae_{s}_bas']:.3f} ; {r[f'mae_{s}_haut']:.3f}]"
    return pd.DataFrame({"modele": tab["modele"], "variables": tab["variables"],
                         "MAE (prévision moyenne)": tab.apply(lambda r: f(r, "moy"), axis=1),
                         "MAE (prévision médiane)": tab.apply(lambda r: f(r, "med"), axis=1)})


# =============================================================================
# 6. TEST D'AJOUT D'UNE VARIABLE (socle -> socle + candidate)
# =============================================================================
def _holm(pvals):
    p = np.asarray(pvals, float)
    aj, courant = np.empty(len(p)), 0.0
    for rang, i in enumerate(np.argsort(p)):
        courant = max(courant, (len(p) - rang) * p[i])
        aj[i] = min(1.0, courant)
    return aj


def tester_ajout_variable(df, modeles=None, candidates=None, n_splits=5, n_repeats=8):
    """
    Pour chaque modèle et variable candidate : différence de MAE (socle + candidate) - socle,
    appariée sur les mêmes plis, avec IC95 % bootstrap (négatif = amélioration).
    GLM tronqués : test du rapport de vraisemblance (1 ddl) corrigé par Holm.
    Règle : retenir une variable si l'IC95 % de dMAE est entièrement < 0 (idéalement pour
    plusieurs modèles) et, pour les GLM, p_LRT_Holm < 0,05.
    """
    modeles = modeles or list(MODELES)
    candidates = candidates or CANDIDATES
    d = construire_variables(df)
    y = d["awards"].to_numpy(float)
    rkf = RepeatedKFold(n_splits=n_splits, n_repeats=n_repeats, random_state=SEED)
    familles = {"ZT-Poisson": "poisson", "ZT-NegBin": "nb"}

    lignes = []
    for mnom in modeles:
        fab = MODELES[mnom].fabrique
        base_moy, base_med = _erreurs_cv(d, y, fab, SOCLE, rkf, n_repeats, n_splits)
        base_moy, base_med = base_moy.mean(axis=0), base_med.mean(axis=0)
        fam = familles.get(mnom)
        ll0 = ZeroTruncGLM(fam).fit(d[SOCLE], y).loglik_ if fam else None
        bloc, p_lrt = [], []
        for c in candidates:
            moy, med = _erreurs_cv(d, y, fab, SOCLE + [c], rkf, n_repeats, n_splits)
            dm = moy.mean(axis=0) - base_moy
            lo, hi = _ic_bootstrap(dm)
            ligne = {"modele": mnom, "variable": c, "dMAE_moy": dm.mean(),
                     "IC_bas": lo, "IC_haut": hi, "films_ameliores": float((dm < 0).mean()),
                     "dMAE_med": np.nan, "p_LRT_Holm": np.nan}
            if fam:
                ligne["dMAE_med"] = (med.mean(axis=0) - base_med).mean()
                ll1 = ZeroTruncGLM(fam).fit(d[SOCLE + [c]], y).loglik_
                p_lrt.append(chi2.sf(max(2 * (ll1 - ll0), 0), 1))
            bloc.append(ligne)
        if fam:
            for ligne, pa in zip(bloc, _holm(p_lrt)):
                ligne["p_LRT_Holm"] = pa
        lignes.extend(bloc)

    tab = pd.DataFrame(lignes)
    tab["verdict"] = np.where(tab["IC_haut"] < 0, "bénéfique", "non démontré")
    return tab


# =============================================================================
# 7. DÉCOMPOSITION DE LA VARIANCE (Shapley sur le R², équivalent « LMG »)
# =============================================================================
# Part de la variance de `awards` expliquée par chaque variable. Le R² d'un sous-ensemble S
# de variables est v(S) ; la contribution d'une variable est sa moyenne marginale
# v(S ∪ {i}) - v(S) sur tous les ordres d'entrée possibles. Les contributions s'additionnent
# exactement au R² total : partage « équitable » quand les variables sont corrélées
# (ex. nominations et nominations²).
#
# R² = 1 - SCR/SCT. Deux versions sont calculées côte à côte :
#   - part_pct (en échantillon, décomposition LMG classique) : « combien de variance de awards
#     cette variable explique-t-elle dans les données ». C'est la lecture principale.
#   - part_pct_cv (hors échantillon, validation croisée 5 plis) : contrôle de robustesse. Avec
#     87 films, une variable peut « expliquer » de la variance en échantillon par pur hasard
#     (ex. un indicateur rare du titre). Une part négative ou > 100 % hors échantillon signale
#     une variable instable ou qui dégrade la prédiction (elle généralise mal).
# La forêt utilise ses prévisions out-of-bag (déjà hors échantillon) pour les deux colonnes ; de
# plus nominations et nominations² (transformation monotone) y sont indiscernables et se
# partagent la même contribution.
def _r2_sous_ensemble(d, y, modele_id, cols, validation=True, n_repeats_cv=2):
    if not cols:
        return 0.0
    nom = d["nominations"].to_numpy(float)
    defn = MODELES[modele_id]
    if defn.oob:
        yhat = defn.fabrique(rapide=True).fit(d[cols], y).predict_oob()
        sse = np.sum((y - yhat) ** 2)
    elif not validation:
        m = defn.fabrique(rapide=True).fit(d[cols], y)
        sse = np.sum((y - _borner(m.predict(d[cols]), nom)) ** 2)
    else:
        rkf = RepeatedKFold(n_splits=5, n_repeats=n_repeats_cv, random_state=SEED)
        sse_rep = np.zeros(n_repeats_cv)
        for i, (tr, te) in enumerate(rkf.split(d)):
            m = defn.fabrique(rapide=True).fit(d.iloc[tr][cols], y[tr])
            p = _borner(m.predict(d.iloc[te][cols]), nom[te])
            sse_rep[i // 5] += np.sum((y[te] - p) ** 2)
        sse = sse_rep.mean()
    return 1.0 - sse / np.sum((y - y.mean()) ** 2)


def _shapley(k, v, n_perm, rng, exact_max):
    phi = np.zeros(k)
    if k <= exact_max:                                   # calcul exact
        for i in range(k):
            autres = [j for j in range(k) if j != i]
            for r in range(k):
                w = factorial(r) * factorial(k - r - 1) / factorial(k)
                for S in combinations(autres, r):
                    phi[i] += w * (v(frozenset(S) | {i}) - v(frozenset(S)))
        return phi
    for _ in range(n_perm):                              # sinon Monte-Carlo sur les ordres
        S, prev = frozenset(), 0.0
        for i in rng.permutation(k):
            S2 = S | {i}
            cur = v(S2)
            phi[i] += cur - prev
            S, prev = S2, cur
    return phi / n_perm


def _parts(d, y, modele_id, cols, n_perm, rng, exact_max, validation):
    cache: dict = {}

    def v(S):
        if S not in cache:
            cache[S] = _r2_sous_ensemble(d, y, modele_id, [cols[i] for i in sorted(S)],
                                         validation)
        return cache[S]

    phi = _shapley(len(cols), v, n_perm, rng, exact_max)
    return phi, float(phi.sum())


def decomposer_variance(df, modele_id, variables, avec_cv=True, n_perm=60,
                        n_boot=0, exact_max=7):
    """
    DataFrame (une ligne par variable), trié par part_pct décroissante :
      contribution_R2 / part_pct          : décomposition en échantillon (lecture principale)
      contribution_R2_cv / part_pct_cv    : même décomposition hors échantillon (robustesse)
      part_pct_IC_bas / _haut             : IC95 % bootstrap de part_pct (si n_boot > 0)
    df.attrs : R2_total, R2_total_cv. Durée : ~2^k ajustements (k variables ; exact si
    k <= exact_max, sinon Monte-Carlo sur n_perm ordres) ; la version CV est la plus lente.
    """
    cols = valider_variables(variables)
    d = construire_variables(df)
    y = d["awards"].to_numpy(float)
    rng = np.random.default_rng(SEED)

    phi, r2 = _parts(d, y, modele_id, cols, n_perm, rng, exact_max, validation=False)
    out = pd.DataFrame({
        "variable": cols,
        "label": [VARIABLES[c].label for c in cols],
        "groupe": [VARIABLES[c].groupe for c in cols],
        "contribution_R2": phi,
        "part_pct": phi / r2 * 100 if r2 > 0 else np.nan,
    })
    out.attrs["R2_total"] = r2

    if avec_cv:
        if MODELES[modele_id].oob:                  # forêt : déjà hors échantillon
            phi_cv, r2_cv = phi, r2
        else:
            phi_cv, r2_cv = _parts(d, y, modele_id, cols, n_perm, rng, exact_max, validation=True)
        out["contribution_R2_cv"] = phi_cv
        out["part_pct_cv"] = phi_cv / r2_cv * 100 if r2_cv > 0 else np.nan
        out.attrs["R2_total_cv"] = r2_cv

    if n_boot > 0:
        parts = []
        for _ in range(n_boot):
            idx = rng.integers(0, len(d), len(d))
            ph, r = _parts(d.iloc[idx].reset_index(drop=True), y[idx], modele_id, cols,
                           n_perm, rng, exact_max, validation=False)
            parts.append(ph / r * 100 if r > 0 else np.full(len(cols), np.nan))
        parts = np.array(parts)
        out["part_pct_IC_bas"] = np.nanpercentile(parts, 2.5, axis=0)
        out["part_pct_IC_haut"] = np.nanpercentile(parts, 97.5, axis=0)

    out = out.sort_values("part_pct", ascending=False).reset_index(drop=True)
    out.attrs.update({"R2_total": r2, **({"R2_total_cv": out.attrs.get("R2_total_cv")}
                                         if avec_cv else {})})
    return out


# =============================================================================
# 8. COEFFICIENTS BOOTSTRAP (GLM tronqués)
# =============================================================================
def _famille(modele_id):
    return {"ZT-Poisson": "poisson", "ZT-NegBin": "nb"}.get(modele_id)


def bootstrap_parametres(d, y, cols, famille, B=1000, seed=SEED):
    rng = np.random.default_rng(seed)
    n = len(d)
    out = []
    for _ in range(B):
        idx = rng.integers(0, n, n)
        out.append(ZeroTruncGLM(famille).fit(d.iloc[idx][cols], y[idx]).theta_)
    return np.array(out)


def coefficients_bootstrap(df, modele_id, variables, B=1000) -> pd.DataFrame:
    """Coefficients, IC95 % bootstrap et rapports de taux exp(coef) d'un GLM tronqué."""
    fam = _famille(modele_id)
    if fam is None:
        raise ValueError("Coefficients disponibles uniquement pour ZT-Poisson et ZT-NegBin.")
    cols = valider_variables(variables)
    d = construire_variables(df)
    y = d["awards"].to_numpy(float)
    m = ZeroTruncGLM(fam).fit(d[cols], y)
    th = bootstrap_parametres(d, y, cols, fam, B)
    lo, hi = np.percentile(th, [2.5, 97.5], axis=0)
    noms = ["intercept"] + cols + (["log_alpha"] if fam == "nb" else [])
    return pd.DataFrame({"coef": m.theta_, "IC95_bas": lo, "IC95_haut": hi,
                         "exp(coef)": np.exp(m.theta_), "part_bootstrap>0": (th > 0).mean(axis=0)},
                        index=noms)


# =============================================================================
# 9. MODÈLE ENTRAÎNÉ + PRÉDICTION (appelé par app.py)
# =============================================================================
class ModeleEntraine:
    """Modèle ajusté sur toutes les données, avec de quoi prédire et quantifier l'incertitude."""

    def __init__(self, df, modele_id, variables, B=500):
        if modele_id not in MODELES:
            raise ValueError(f"Modèle inconnu : {modele_id}. Disponibles : {list(MODELES)}")
        self.modele_id = modele_id
        self.variables = valider_variables(variables)
        self.ref = construire_variables(df)
        self.y = self.ref["awards"].to_numpy(float)
        self.modele = MODELES[modele_id].fabrique().fit(self.ref[self.variables], self.y)
        fam = _famille(modele_id)
        self.thetas = (bootstrap_parametres(self.ref, self.y, self.variables, fam, B)
                       if fam and B > 0 else None)
        self.bornes = {"annee": (int(df.year.min()), int(df.year.max())),
                       "nominations": (int(df.nominations.min()), int(df.nominations.max()))}

    @property
    def titre_requis(self):
        return [v for v in self.variables if VARIABLES[v].besoin_titre]

    def predire(self, annee, nominations, titre=None, niveau=0.90, n_sim=2000,
                n_comparables=5, seed=SEED):
        """
        Dict : moyenne, mediane (ou None), intervalle (ou None), probabilites (ou None),
        comparables (DataFrame), avertissements (liste).
        Intervalle et probabilités : modèles ZT uniquement.
        """
        if nominations < 1:
            raise ValueError("Le nombre de nominations doit être >= 1.")
        if self.titre_requis and not (titre or "").strip():
            raise ValueError(f"Le titre du film est requis pour : {self.titre_requis}")
        x = construire_variables(pd.DataFrame(
            {"year": [annee], "title": [titre or ""], "nominations": [nominations]}
        ))[self.variables]

        res = {"modele": self.modele_id, "variables": self.variables, "niveau": niveau,
               "mediane": None, "intervalle": None, "probabilites": None}
        m = self.modele
        if isinstance(m, ZeroTruncGLM):
            pmf = m.pmf_grid(x)[0]
            ks = np.arange(1, KMAX + 1)
            res["moyenne"] = float(m.predict(x)[0])
            res["mediane"] = int(m.predict_median(x)[0])
            res["probabilites"] = {int(k): float(p) for k, p in zip(ks, pmf) if p >= 0.01}
            if self.thetas is not None:       # incertitude des paramètres + bruit d'échantillonnage
                rng = np.random.default_rng(seed)
                tir = []
                for th in self.thetas[rng.integers(0, len(self.thetas), n_sim)]:
                    p = m.pmf_grid(x, theta=th)[0]
                    tir.append(rng.choice(ks, p=p / p.sum()))
                a = (1 - niveau) / 2
                lo, hi = np.quantile(tir, [a, 1 - a])
                res["intervalle"] = (int(lo), int(hi))
        else:
            res["moyenne"] = float(_borner(m.predict(x), [nominations])[0])

        ref = self.ref[["title", "year", "nominations", "awards"]].copy()
        ref["_d"] = (ref["nominations"] - nominations).abs() * 10 + (ref["year"] - annee).abs()
        res["comparables"] = (ref.sort_values("_d").head(n_comparables)
                              .drop(columns="_d").reset_index(drop=True))

        (a0, a1), (n0, n1) = self.bornes["annee"], self.bornes["nominations"]
        av = []
        if not a0 <= annee <= a1:
            av.append(f"Année hors de la période observée ({a0}-{a1}) : extrapolation.")
        if not n0 <= nominations <= n1:
            av.append(f"Nominations hors de l'intervalle observé ({n0}-{n1}) : extrapolation.")
        av.append("Prévision conditionnelle à au moins une récompense "
                  "(la base ne contient que des films primés).")
        res["avertissements"] = av
        return res


def entrainer(df, modele_id, variables, B=500) -> ModeleEntraine:
    return ModeleEntraine(df, modele_id, variables, B=B)


# =============================================================================
# 10. EDA ET LIGNE DE COMMANDE
# =============================================================================
def eda(df):
    print(f"{len(df)} films, années {df.year.min()}-{df.year.max()} "
          f"({df.year.nunique()} valeurs distinctes)")
    print("Films par année :", df.year.value_counts().sort_index().to_dict())
    print("Répartition des récompenses :", df.awards.value_counts().sort_index().to_dict())
    print(f"awards minimum = {df.awards.min()} -> cible tronquée en zéro "
          f"(part de films à 1 prix : {(df.awards == 1).mean():.0%})")
    print(f"Corrélation nominations/awards : {df[['nominations', 'awards']].corr().iloc[0, 1]:.2f}")
    s = df.awards - 1
    print(f"Variance/moyenne de (awards-1) : {s.var() / s.mean():.2f}")
    t = df.groupby("nominations").awards.agg(moyenne="mean", effectif="count").round(2)
    print("\nRécompenses moyennes par nombre de nominations :\n", t.T.to_string())


def _titre_section(txt):
    print("\n" + "=" * 72 + f"\n{txt}\n" + "=" * 72)


def _configs_par_defaut():
    configs = {}
    for m in MODELES:
        configs[f"{m} | socle"] = (m, SOCLE)
        configs[f"{m} | socle + nominations²"] = (m, SOCLE + ["nom_carre"])
        configs[f"{m} | toutes variables"] = (m, list(VARIABLES))
    return configs


def main():
    ap = argparse.ArgumentParser(description="Projet 3 - modélisation des récompenses aux Oscars")
    ap.add_argument("commande", choices=["eda", "comparer", "variables", "variance",
                                         "coefficients", "tout"])
    ap.add_argument("--data", default="oscars_brut.csv")
    ap.add_argument("--out", default="sorties")
    ap.add_argument("--modele", default="ZT-Poisson", choices=list(MODELES))
    ap.add_argument("--variables", nargs="*", default=SOCLE + ["nom_carre"],
                    help="variables du modèle (le socle est toujours inclus)")
    ap.add_argument("--repeats", type=int, default=10, help="répétitions de la CV")
    ap.add_argument("--B", type=int, default=1000, help="rééchantillons bootstrap")
    ap.add_argument("--sans-cv", action="store_true",
                    help="décomposition : ne pas calculer la version hors échantillon (plus rapide)")
    a = ap.parse_args()

    df = charger_donnees(a.data)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 200)

    if a.commande in ("eda", "tout"):
        _titre_section("EDA")
        eda(df)
    if a.commande in ("comparer", "tout"):
        _titre_section(f"Validation croisée 5 x {a.repeats} (MAE [IC95 % bootstrap])")
        tab = evaluer_cv(df, _configs_par_defaut(), n_repeats=a.repeats)
        tab.to_csv(out / "comparaison_cv.csv", index=False)
        print(formater_cv(tab).to_string(index=False))
    if a.commande in ("variables", "tout"):
        _titre_section("Test d'ajout d'une variable au socle (dMAE < 0 = amélioration)")
        tab = tester_ajout_variable(df, n_repeats=min(a.repeats, 8))
        tab.to_csv(out / "test_variables.csv", index=False)
        print(tab.round(3).to_string(index=False))
    if a.commande in ("variance", "tout"):
        _titre_section(f"Décomposition de la variance - {a.modele} - {a.variables}")
        dv = decomposer_variance(df, a.modele, a.variables, avec_cv=not a.sans_cv)
        dv.to_csv(out / "decomposition_variance.csv", index=False)
        print(dv.round(3).to_string(index=False))
        print(f"R² total en échantillon : {dv.attrs['R2_total']:.3f}"
              + (f" | hors échantillon : {dv.attrs['R2_total_cv']:.3f}"
                 if "R2_total_cv" in dv.attrs else ""))
    if a.commande in ("coefficients", "tout") and _famille(a.modele):
        _titre_section(f"Coefficients bootstrap - {a.modele} (B={a.B})")
        print(coefficients_bootstrap(df, a.modele, a.variables, B=a.B).round(3).to_string())


if __name__ == "__main__":
    main()
