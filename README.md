# Comparateur des programmes — Présidentielle 2027

Site en ligne : https://programmes-presidentielle-2027.vercel.app/ (aussi sur https://robuys.github.io/comparateur-presidentielle-2027/ et https://claude.ai/artifact/DK31me14n3fZS2apRNme2r)

Chaque push sur `main` republie le site sur Vercel (projet `programmes-presidentielle-2027`, dossier racine `site/`) et, s'il modifie `site/`, sur GitHub Pages via GitHub Actions.

- `data/` : fichiers bruts de data.gouv.fr (Swipe Your President, relevé du 30 novembre 2026, Licence Ouverte 2.0)
- `build/build.py` : regroupe les mesures en 13 thèmes communs et repère les 24 positions clés par mots-clés, puis produit `site/data.json`
- `site/` : la page (`index.html`) et ses données (`data.json`)

## Mettre à jour avec un nouveau relevé

1. Télécharger les deux CSV depuis https://www.data.gouv.fr/datasets/programmes-presidentielle-2027-qui-a-publie-son-programme-quand-et-les-mesures-par-theme-swipe-your-president
   et les enregistrer sous `data/mesures.csv` (mesures par thème) et `data/suivi.csv` (une ligne par candidat).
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
