# Comparateur des programmes — Présidentielle 2027

Site en ligne : https://programmes-presidentielle-2027.vercel.app/ (aussi sur https://robuys.github.io/comparateur-presidentielle-2027/ et https://claude.ai/artifact/DK31me14n3fZS2apRNme2r)

Chaque push sur `main` republie le site sur Vercel (projet `programmes-presidentielle-2027`, dossier racine `site/`) et, s'il modifie `site/`, sur GitHub Pages via GitHub Actions.

- `data/` : fichiers bruts de data.gouv.fr (Swipe Your President, relevé du 30 novembre 2026, Licence Ouverte 2.0)
- `build/build.py` : regroupe les mesures en 13 thèmes communs et repère les 24 positions clés par mots-clés, puis produit `site/data.json`
- `site/` : la page (`index.html`) et ses données (`data.json`)

## Mise à jour automatique

Chaque lundi à 5 h UTC, le workflow « Mettre à jour les programmes » (`.github/workflows/update.yml`) :

1. télécharge le dernier relevé publié sur data.gouv.fr (`build/fetch.py`) ;
2. régénère `site/data.json` (`build/build.py`), qui refuse de publier des fichiers tronqués ou dont les colonnes ont changé ;
3. s'il y a du nouveau, fait un commit sur `main` : Vercel redéploie seul, et le workflow relance GitHub Pages.

Un nouveau code de thème est classé par mots-clés et un nouveau candidat analysé reçoit une couleur provisoire : les deux sont signalés en « ATTENTION » dans le résumé du workflow, pour compléter `CODE_MAP` ou `CAND` dans `build/build.py`. On peut lancer une mise à jour à la main depuis l'onglet Actions (« Run workflow ») ou avec `gh workflow run update.yml`.

## Mettre à jour avec un nouveau relevé (à la main)

1. Télécharger les derniers fichiers :

   ```bash
   python3 -I build/fetch.py data
   ```
2. Régénérer les données :

   ```bash
   python3 -I build/build.py data site/data.json
   ```

   Le script affiche le nombre de mesures par thème et par question clé. S'il s'arrête sur une `KeyError`, un candidat a un nouveau code de thème : l'ajouter dans `CODE_MAP`. Un nouveau candidat analysé s'ajoute dans `CAND` (nom court et couleur).
3. Tester en local (la page charge `data.json`, il faut donc un serveur) :

   ```bash
   python3 -m http.server 8765 --directory site
   ```

4. Republier l'artefact avec `index.html` et `data.json` (demander à Claude de republier l'artefact ci-dessus).
