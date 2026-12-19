"""
Collecte des films primés aux Oscars (2010-2015)
Source : https://www.scrapethissite.com/pages/ajax-javascript/
Le contenu de chaque année est chargé en AJAX : on clique sur l'année puis on attend le tableau.
Lancement : python scraper_oscars.py
"""
import time
from datetime import datetime, timezone

import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

URL = "https://www.scrapethissite.com/pages/ajax-javascript/"
FICHIER_SORTIE = "oscars_films.csv"


def collecter(visible=False):
    options = Options()
    if not visible:
        options.add_argument("--headless=new")      # navigateur invisible

    driver = webdriver.Edge(options=options)
    attente = WebDriverWait(driver, 20)
    date_collecte = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lignes = []

    try:
        driver.get(URL)
        liens = attente.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "a.year-link")))
        annees = [lien.text.strip() for lien in liens]

        for annee in annees:
            anciennes = driver.find_elements(By.CSS_SELECTOR, "tr.film")
            driver.find_element(By.ID, annee).click()

            if anciennes:
                attente.until(EC.staleness_of(anciennes[0]))
            attente.until(EC.invisibility_of_element_located((By.ID, "loading")))
            films = attente.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "tr.film")))

            for f in films:
                bp = f.find_element(By.CSS_SELECTOR, "td.film-best-picture")
                lignes.append({
                    "titre": f.find_element(By.CSS_SELECTOR, "td.film-title").text.strip(),
                    "annee": int(annee),
                    "nominations": int(f.find_element(By.CSS_SELECTOR, "td.film-nominations").text),
                    "recompenses": int(f.find_element(By.CSS_SELECTOR, "td.film-awards").text),
                    "best_picture": len(bp.find_elements(By.CSS_SELECTOR, "i.glyphicon-flag")) > 0,
                    "url_source": URL,
                    "date_collecte": date_collecte,
                })
            print(f"{annee} : {len(films)} films")
            time.sleep(1)
    finally:
        driver.quit()

    return pd.DataFrame(lignes)


if __name__ == "__main__":
    df = collecter()
    df = df.drop_duplicates(subset=["titre", "annee"])
    df.to_csv(FICHIER_SORTIE, index=False, encoding="utf-8")
    print(f"{len(df)} films enregistrés dans {FICHIER_SORTIE}")