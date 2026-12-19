# OscarInsight : prévision du nombre d'Oscars

Application Streamlit du projet n°3 (Groupe 3, ISE3 ISSEA 2026-2027) : prédire le nombre de
récompenses d'un film aux Oscars à partir de ses nominations et de son année.

## Contenu du dossier

| Fichier | Rôle |
|---|---|
| `app.py` | L'application (4 pages) |
| `modeling.py` | Modèles, validation et décomposition de la variance, importés par l'application |
| `oscars_films.csv` | Les 87 films collectés (2010-2015), avec l'URL source et la date de collecte |
| `scraper_oscars.py` | Collecte Selenium (Edge), utilisée par le bouton « Mettre à jour les données » |
| `.streamlit/config.toml` | Thème sombre de l'application (dossier caché : le garder) |
| `requirements.txt` | Bibliothèques nécessaires |

## Installation (Windows, une seule fois)

Ouvrir un terminal dans ce dossier, puis :

```
python -m venv env_app
.\env_app\Scripts\activate
pip install -r requirements.txt
```

Si PowerShell refuse d'activer l'environnement :
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned`, puis relancer l'activation.

## Lancement

```
.\env_app\Scripts\activate
streamlit run app.py
```

L'application s'ouvre dans le navigateur à l'adresse http://localhost:8501.
Au premier lancement, elle entraîne et valide les modèles : compter quelques secondes.
Pour l'arrêter : Ctrl+C dans le terminal.

## Les pages

1. **Accueil** : chiffres clés, relation nominations-récompenses, erreur de chaque modèle, films les plus récompensés.
2. **Nominations et récompenses** : analyse exploratoire avec filtres (relation, par cérémonie, classement, Best Picture).
3. **Prévoir un film** : saisie de l'année et des nominations ; prévision, médiane, intervalle de prévision à 90 %,
   films comparables et décomposition de la variance (choix des variables du modèle).
4. **Données et collecte** : contrôles de qualité, filtres (années, nominations, récompenses), recherche,
   téléchargement du CSV et relance de la collecte.

## Le modèle

- Modèle retenu : **Poisson tronqué en zéro** (ZT-Poisson), variables nominations, année et nominations².
  Le site ne liste que des films primés : la cible commence à 1, d'où la troncature.
- Les erreurs affichées sur l'accueil sont calculées par **validation par cérémonie** : chaque année est prédite
  par un modèle entraîné sur les cinq autres.
- Best Picture n'est pas utilisé : c'est lui-même une récompense, connue seulement après la cérémonie.

## Mettre à jour les données

Le bouton de la page « Données et collecte » lance `scraper_oscars.py` (Microsoft Edge requis). Le modèle se
réentraîne automatiquement sur le nouveau CSV. On peut aussi lancer la collecte seule : `python scraper_oscars.py`.

Source des données : https://www.scrapethissite.com/pages/ajax-javascript/
