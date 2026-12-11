"""Download the latest CSV files of the data.gouv.fr dataset into data/.
Usage: python3 -I build/fetch.py <data_dir>

Resource URLs change with every upload, so they are looked up through the
data.gouv.fr API and matched on their file name."""
import json, sys, urllib.request

DATASET = "programmes-presidentielle-2027-qui-a-publie-son-programme-quand-et-les-mesures-par-theme-swipe-your-president"
API = f"https://www.data.gouv.fr/api/1/datasets/{DATASET}/"
FILES = {  # end of the resource URL -> local name
    "mesures-des-programmes-par-theme.csv": "mesures.csv",
    "programmes-presidentielle-2027.csv": "suivi.csv",
    "lisezmoi.txt": "lisezmoi.txt",
}
UA = {"User-Agent": "comparateur-presidentielle-2027 (github.com/RoBuys/comparateur-presidentielle-2027)"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


out = sys.argv[1]
meta = json.loads(get(API))
found = {}
for res in meta["resources"]:
    for suffix, name in FILES.items():
        if res["url"].endswith("/" + suffix) and name not in found:
            found[name] = res["url"]
missing = [n for n in FILES.values() if n not in found]
if missing:
    sys.exit(f"Fichiers introuvables dans le jeu de données : {missing}")
for name, url in found.items():
    data = get(url)
    if name.endswith(".csv") and not data.lstrip(b"\xef\xbb\xbf").startswith(b"identifiant_candidat,"):
        sys.exit(f"{name} : en-tête inattendu, mise à jour abandonnée")
    open(f"{out}/{name}", "wb").write(data)
    print(f"{name}: {len(data)} octets")
# Date of the release, shown on the site ("relevé publié le …").
json.dump({"last_modified": meta.get("last_modified", "")}, open(f"{out}/source.json", "w"))
print("Jeu de données modifié le", meta.get("last_modified", "?"))
