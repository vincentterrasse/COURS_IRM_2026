"""Exercice (à compléter) : que veut dire le nom de la rue d'un point GPS ?

Fil : 1) géocodage inverse BAN (coordonnées -> rue)  2) un LLM classe le nom de la rue
      3) sortie structurée (Pydantic) : catégorie, personnage éventuel, confiance, justification.
Prérequis : pip install requests google-genai pydantic
Clef : variable d'environnement GEMINI_API_KEY (jamais dans le code).
"""
import json
from typing import Literal

from dotenv import load_dotenv
load_dotenv()

import requests
from google import genai
from google.genai import types
from pydantic import BaseModel

URL_REVERSE = "https://data.geopf.fr/geocodage/reverse"
MODELE = "gemini-3.5-flash-lite"

# Limites de la France métropolitaine (Corse comprise), en degrés
LAT_MIN, LAT_MAX = 41.3, 51.1
LON_MIN, LON_MAX = -5.2, 9.6


# ---------- Garde-fou : rester en France métropolitaine ----------
def en_france_metropolitaine(lat: float, lon: float) -> bool:
    # TODO 0 : renvoyer True si lat est entre LAT_MIN et LAT_MAX ET lon entre LON_MIN et LON_MAX
    return ...


# ---------- Étape 1 : géocodage inverse BAN (aucune clef) ----------
def rue_depuis_coordonnees(lat: float, lon: float) -> dict:
    """Renvoie la rue (et la commune) de l'adresse la plus proche du point."""
    if not en_france_metropolitaine(lat, lon):
        raise ValueError(f"({lat}, {lon}) est hors de la France métropolitaine")
    # TODO 1a : appeler URL_REVERSE avec requests.get, paramètres lon et lat
    #           (attention : la longitude vient avant la latitude)
    reponse = ...
    reponse.raise_for_status()
    features = reponse.json()["features"]
    if not features:
        raise ValueError("aucune adresse trouvée près de ce point")
    p = features[0]["properties"]
    # TODO 1b : renvoyer un dict avec "rue" (p["street"], à défaut p["name"]) et "commune" (p["city"])
    return {"rue": ..., "commune": ...}


# ---------- Étape 3 : la forme de la sortie (schéma Pydantic) ----------
class ClasseRue(BaseModel):
    # TODO 3 : compléter le schéma
    #   categorie : "personnage", "evenement", "lieu" ou "nom_commun" (Literal)
    #   personnage : le nom de la personne si c'est un personnage, sinon None (str | None)
    #   confiance : "faible", "moyenne" ou "elevee" (Literal)
    #   justification : une phrase (str)
    ...


# ---------- Étape 2 : appliquer un LLM au nom de la rue ----------
def classer_nom_de_rue(rue: str, commune: str) -> ClasseRue:
    client = genai.Client()  # lit GEMINI_API_KEY
    # TODO 2a : écrire la consigne : rôle, les quatre catégories avec un exemple chacune,
    #           et que faire en cas de doute (confiance faible plutôt qu'inventer)
    consigne = "..."
    r = client.models.generate_content(
        model=MODELE,
        contents=f"Rue : {rue}\nCommune : {commune}",
        config=types.GenerateContentConfig(
            system_instruction=consigne,
            temperature=0,
            # TODO 2b : demander du JSON (response_mime_type) conforme à ClasseRue (response_schema)
        ),
    )
    # TODO 2c : renvoyer l'objet ClasseRue déjà validé (r.parsed)
    return ...


# ---------- L'outil complet ----------
def classer_rue(lat: float, lon: float) -> dict:
    adresse = rue_depuis_coordonnees(lat, lon)
    classe = classer_nom_de_rue(adresse["rue"], adresse["commune"])
    return {**adresse, **classe.model_dump()}


if __name__ == "__main__":
    import sys

    if len(sys.argv) == 3:
        # Usage : python exercice_ban_corrige.py 48.8647 2.3791
        points = [(float(sys.argv[1]), float(sys.argv[2]))]
    else:
        # Coordonnées approximatives (lat, lon) : la BAN renvoie l'adresse la plus proche,
        # la rue obtenue peut donc différer légèrement de celle attendue.
        points = [
            (48.8647, 2.3791),   # près de la rue Oberkampf (Paris)
            (48.8685, 2.3312),   # près de la rue de la Paix (Paris)
            (48.8769, 2.3580),   # près de la rue du 8 Mai 1945 (Paris)
            (48.8607, 2.3392),   # près de la rue de Rivoli (Paris)
            (48.8697, 2.3076),   # près de l'avenue des Champs-Élysées (Paris)
            (40.7128, -74.0060),  # New York : doit être refusé
        ]
    for lat, lon in points:
        try:
            print((lat, lon), "->", json.dumps(classer_rue(lat, lon), ensure_ascii=False, indent=2))
        except ValueError as e:
            print((lat, lon), "-> refusé :", e)
