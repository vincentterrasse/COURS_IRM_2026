# Exercice en binôme : que veut dire le nom d'une rue ?

Durée : 15 minutes, en binôme, suivies d'un débrief de 3 minutes.

## Objectif

À partir de coordonnées GPS, construire un petit outil qui répond à la question : **le nom de la rue désigne-t-il un personnage, un événement historique, un lieu ou un nom commun ?**

L'outil enchaîne trois étapes :

1. **Appeler la BAN** (Base adresse nationale) en géocodage inverse : on envoie une latitude et une longitude, on récupère la rue la plus proche. Aucune clef n'est nécessaire.
2. **Appliquer un LLM** (Gemini) au nom de la rue pour le classer.
3. **Obtenir une sortie structurée** avec Pydantic : catégorie, personnage éventuel, confiance et justification.

Exemples de ce que l'on attend : la rue Oberkampf est un personnage (un industriel), la rue du 8 Mai 1945 un événement, la rue de la Paix un nom commun, la rue de Rivoli un lieu (ou un événement : la bataille).

## Avant de commencer

### 1. Python

Il faut Python 3.10 ou plus récent. Pour vérifier : `python --version` (ou `python3 --version`).

### 2. Installer les dépendances

Dans le dossier de l'exercice, exécuter le fichier `requirements.txt` avec pip. Il est conseillé de passer par un environnement virtuel :

```bash
python -m venv .venv

# macOS / Linux
source .venv/bin/activate
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

### 3. Créer sa clef Gemini (une par binôme)

1. Se connecter avec un compte Google sur [Google AI Studio](https://aistudio.google.com/).
2. Créer une clef API (niveau gratuit).
3. Dans le dossier de l'exercice, créer un fichier nommé `.env` contenant une seule ligne :

```
GEMINI_API_KEY=votre_clef_ici
```

Règles à respecter :

- **Ne jamais écrire la clef dans le code**, ni la publier dans un dépôt Git. Le fichier `.env` doit rester local.
- Une clef par binôme : les limites du niveau gratuit s'appliquent par projet Google, pas par clef.
- Le niveau gratuit peut servir à améliorer les produits du fournisseur : n'envoyer que des données publiques (ici, des noms de rues).

## Consignes

Ouvrir `exercice_ban.py` et compléter les **sept TODO**, dans l'ordre du fichier :

| TODO | À faire |
|---|---|
| 0 | Garde-fou : renvoyer `True` si le point est en France métropolitaine |
| 1a | Appeler la BAN en géocodage inverse avec `requests.get` |
| 1b | Extraire la rue et la commune de la réponse |
| 3 | Écrire le schéma Pydantic `ClasseRue` |
| 2a | Écrire la consigne (prompt système) du LLM |
| 2b | Configurer la sortie JSON conforme au schéma |
| 2c | Renvoyer l'objet déjà validé |

### Limites à respecter

Les coordonnées doivent rester en **France métropolitaine, Corse comprise** :

- latitude de 41,3 à 51,1 ;
- longitude de −5,2 à 9,6.

En dehors de ces limites, le script doit refuser le point avant tout appel réseau.

### Pièges à connaître

- Dans l'appel à la BAN, la **longitude vient avant la latitude**.
- La BAN renvoie l'adresse la plus proche du point : la rue obtenue peut différer légèrement de celle que vous attendiez.
- Une consigne vague donne une classification vague : donnez au modèle les quatre catégories, avec un exemple chacune, et dites-lui quoi faire en cas de doute (une confiance faible plutôt qu'une invention).
- Le nom du modèle (`MODELE`, en haut du script) peut changer : s'il est refusé, vérifier le nom dans AI Studio.

## Lancer le script

Avec les points de test fournis (cinq à Paris et un à New York, qui doit être refusé) :

```bash
python exercice_ban.py
```

Avec vos propres coordonnées (latitude, puis longitude), par exemple celles de votre rue, relevées sur votre téléphone :

```bash
python exercice_ban.py 48.8647 2.3791
```

## Pour le débrief

Quand l'outil fonctionne, testez des rues qui posent problème et notez les réponses :

- rue de la Paix (nom commun) ;
- rue de Rivoli (lieu ou événement ?) ;
- rue du 8 Mai 1945 (événement) ;
- rue Saint-Honoré (un saint est-il un personnage ?) ;
- une rue de votre choix, dans une petite commune.

Questions à vous poser :

- Le modèle a-t-il toujours raison ? Comment le savoir, puisqu'il n'y a pas de réponse de référence ?
- À quoi servent la confiance et la justification ?
- Que se passe-t-il si vous changez la consigne ?
