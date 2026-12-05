"""Build data.json for the comparator from the two data.gouv CSV files.
Usage: python3 -I build.py <data_dir> <out.json>"""
import csv, json, re, sys, collections

src, out = sys.argv[1], sys.argv[2]
mes = list(csv.DictReader(open(f"{src}/mesures.csv", encoding="utf-8")))
suivi = list(csv.DictReader(open(f"{src}/suivi.csv", encoding="utf-8")))

# Canonical themes shared by every candidate.
THEMES = [
    ("economie", "Économie, budget et impôts", r"impôt|taxe|fiscal|dette|déficit|budget|dépense|entreprise|industri|économi|TVA|finance|banque|fortune|héritage|succession|épargne|commerce|normes"),
    ("travail", "Travail, salaires et retraites", r"salaire|SMIC|travail|emploi|chômage|retraite|pension|syndica|heures|RSA|aides sociales"),
    ("sante", "Santé et solidarités", r"santé|soin|médecin|hôpita|malad|handicap|fin de vie|dépendance|grand âge|EHPAD|pauvreté|Sécurité sociale|psychi|pharma"),
    ("education", "École, université et recherche", r"école|élève|enseign|professeur|collège|lycée|universit|étudiant|recherche|scolaire|bac\b|apprentissage"),
    ("famille", "Familles, enfance et égalité", r"famill|enfant|natalité|parent|femme|égalité|discrimination|écran|réseaux sociaux|jeunes|jeunesse|LGBT|racisme"),
    ("logement", "Logement, territoires et outre-mer", r"logement|loyer|HLM|urbanis|commune|territoir|rural|outre-mer|Mayotte|décentralis|banlieue|service public local|transport"),
    ("ecologie", "Écologie, énergie et climat", r"climat|énergie|nucléaire|électri|éolien|solaire|carbone|fossile|biodiversité|océan|forêt|eau\b|animal|animaux|voiture|transport|rail|écolog|nature|pollution"),
    ("agriculture", "Agriculture et alimentation", r"agricult|agricole|paysan|alimenta|pêche|élevage|pesticide|glyphosate|Mercosur"),
    ("securite", "Sécurité et justice", r"police|gendarm|sécurité|délinqu|drogue|narco|trafic|terror|justice|juge|peine|prison|détenu|impunité|crimin"),
    ("immigration", "Immigration et asile", r"immigr|étranger|asile|frontière|nationalité|titre de séjour|régularis|clandestin|OQTF|expulsion|intégration|droit du sol|\bAME\b"),
    ("institutions", "Institutions et démocratie", r"référendum|\bRIC\b|Constitution|Parlement|Assemblée|Sénat|49\.3|dissolution|élection|vote|démocrat|République|laïcité|État\b|administration|fonctionnaire|fonction publique|bureaucrat|élus|collectivité"),
    ("international", "Europe, défense et diplomatie", r"Europe|européen|\bUE\b|euro\b|OTAN|défense|armée|militaire|Ukraine|Russie|Chine|diplomat|traité|guerre|Frexit|international|étrangère"),
    ("numerique", "Numérique, IA, culture et médias", r"numérique|intelligence artificielle|\bIA\b|cyber|données|internet|médias|presse|audiovisuel|culture|patrimoine|sport|association|spati|espace"),
]
TID = [t[0] for t in THEMES]
TRX = {t[0]: re.compile(t[2], re.I if t[0] not in () else 0) for t in THEMES}

# Which canonical themes each source theme code may fall into (first = default).
CODE_MAP = {
    "ecole": ["education"], "education": ["education"], "enseignement-superieur": ["education"],
    "education-jeunesse": ["education", "famille"], "education-culture": ["education", "numerique"],
    "recherche-ia": ["education", "numerique"],
    "salaires-travail": ["travail"], "travail-salaires": ["travail"], "retraites": ["travail"],
    "travail-retraites": ["travail"], "travail-entreprises": ["travail", "economie"],
    "retraites-famille": ["travail", "famille"], "retraites-sante": ["travail", "sante"],
    "dette-impots": ["economie"], "impots": ["economie"], "economie": ["economie", "numerique"],
    "economie-industrie": ["economie"], "economie-dette": ["economie"], "economie-impots": ["economie"],
    "economie-budget": ["economie"], "impots-finances-publiques": ["economie"], "comptes-publics": ["economie"],
    "industrie-entreprises": ["economie"], "entreprises-industrie": ["economie", "numerique"],
    "entreprises-industrie-agriculture": ["economie", "agriculture"], "ia-economie": ["numerique", "economie"],
    "logement-heritage": ["logement", "economie"], "logement": ["logement"], "logement-transports": ["logement", "ecologie"],
    "logement-territoires": ["logement"], "territoires-outre-mer": ["logement"], "outre-mer": ["logement"],
    "energie-logement": ["ecologie", "logement"],
    "sante": ["sante", "famille"], "sante-securite-sociale": ["sante"], "sante-solidarites": ["sante"],
    "solidarites": ["sante", "famille"], "handicap": ["sante"],
    "enfance-familles": ["famille"], "famille": ["famille"], "protection-enfance": ["famille"],
    "egalite-droits": ["famille"], "egalite-handicap-outre-mer": ["famille", "sante", "logement"],
    "medias-egalite-culture": ["numerique", "famille"],
    "securite": ["securite"], "justice": ["securite"], "securite-justice": ["securite"],
    "securite-immigration": ["securite", "immigration"], "securite-defense": ["securite", "international"],
    "immigration": ["immigration"],
    "energie-transports": ["ecologie"], "climat-eau-animaux": ["ecologie"], "ecologie-energie": ["ecologie"],
    "energie": ["ecologie"], "energie-electricite": ["ecologie"], "climat-eau": ["ecologie"], "nature-animaux": ["ecologie"],
    "agriculture": ["agriculture"], "agriculture-alimentation": ["agriculture"],
    "institutions": ["institutions"], "ric-constitution": ["institutions"], "institutions-etat": ["institutions"],
    "etat-administration": ["institutions"], "etat-bureaucratie": ["institutions"],
    "europe": ["international"], "europe-commerce": ["international", "agriculture"], "defense": ["international"],
    "defense-international": ["international"], "defense-europe-international": ["international"],
    "europe-international": ["international"],
    "medias-culture": ["numerique"], "culture": ["numerique"], "intelligence-artificielle": ["numerique"],
    "ia-numerique": ["numerique"], "sciences-numerique-culture": ["numerique", "education"],
}

def classify(code, text):
    opts = CODE_MAP[code]
    if len(opts) == 1:
        return opts[0]
    scores = [(len(TRX[o].findall(text)), -i, o) for i, o in enumerate(opts)]
    return max(scores)[2]

# Key debates: concrete questions, with the pattern that finds each candidate's measures on it.
DEBATES = [
    ("retraites", "Âge de départ à la retraite", "travail", r"âge (légal )?de (départ|la retraite)|retraite à \d\d|\b6[0-7] ans\b.*retraite|retraite.*\b6[0-7] ans\b|annuités|durée de cotisation"),
    ("smic", "SMIC et salaires", "travail", r"\bSMIC\b|salaire minimum|hausse des salaires|augmenter les salaires"),
    ("temps-travail", "Temps de travail", "travail", r"\b3[25] heures\b|semaine de (quatre|4) jours|heures supplémentaires"),
    ("fortune", "Impôt sur la fortune et l'héritage", "economie", r"\bISF\b|impôt sur la fortune|grandes fortunes|héritage|droits de succession|successions"),
    ("dette", "Dette et déficit public", "economie", r"\bdette\b|\bdéficit"),
    ("nucleaire", "Nucléaire", "ecologie", r"nucléaire|\bEPR2?\b|réacteurs?\b"),
    ("eolien", "Éolien et renouvelables", "ecologie", r"éolien|renouvelable|photovolta|solaire"),
    ("voiture", "Voiture thermique et électrique", "ecologie", r"voiture|véhicule électrique|thermique"),
    ("pesticides", "Pesticides et Mercosur", "agriculture", r"pesticide|glyphosate|Mercosur|libre-échange"),
    ("ric", "Référendum et RIC", "institutions", r"\bRIC\b|référendum"),
    ("regime", "49.3, proportionnelle, 6e République", "institutions", r"49\.3|proportionnelle|6e République|VIe République|Assemblée constituante"),
    ("fonction-publique", "Fonction publique", "institutions", r"fonctionnaires|fonction publique|agents publics"),
    ("ame", "Aide médicale d'État et droit du sol", "immigration", r"\bAME\b|aide médicale d.État|droit du sol|naturalisation"),
    ("regularisation", "Régularisations et expulsions", "immigration", r"régularis|OQTF|expuls|reconduite|quotas?"),
    ("prisons", "Prisons et peines", "securite", r"prison|détenu|peines? planchers?|courtes peines"),
    ("drogue", "Drogue et cannabis", "securite", r"cannabis|narco|stupéfiant|drogue"),
    ("fin-de-vie", "Fin de vie", "sante", r"fin de vie|aide à mourir|euthanasie|soins palliatifs"),
    ("deserts", "Déserts médicaux", "sante", r"déserts? médica|installation des médecins|médecins? (généralistes?|libéraux)"),
    ("ecrans", "Écrans et réseaux sociaux des enfants", "famille", r"écrans?|réseaux sociaux|portable"),
    ("ukraine", "Ukraine, Russie et OTAN", "international", r"Ukraine|Russie|\bOTAN\b"),
    ("europe", "Traités européens et euro", "international", r"traités? européens?|Frexit|sortir de l.(UE|Union)|\beuro\b|Commission européenne"),
    ("service", "Service militaire ou national", "international", r"service (militaire|national)|conscription"),
    ("logement-social", "Logement social et loyers", "logement", r"logements? sociaux|\bHLM\b|encadrement des loyers|loyers?"),
    ("ia", "Intelligence artificielle", "numerique", r"intelligence artificielle|\bIA\b"),
]

# Candidates: colour, short name, family (ordering on the political spectrum as self-declared by party).
CAND = {
    "jean-luc-melenchon": ("Mélenchon", "#c8102e"),
    "marine-tondelier": ("Tondelier", "#2e9d4b"),
    "dominique-de-villepin": ("Villepin", "#0f7c8c"),
    "gabriel-attal": ("Attal", "#f2a900"),
    "edouard-philippe": ("Philippe", "#1d9bd7"),
    "david-lisnard": ("Lisnard", "#e86f2c"),
    "bruno-retailleau": ("Retailleau", "#1e3f9e"),
    "juan-branco": ("Branco", "#6b4f3a"),
}

# Candidates left out of the comparison (still listed in the publication tracker).
EXCLUDED = {"clara-egger"}
mes = [m for m in mes if m["identifiant_candidat"] not in EXCLUDED]

theme_counter = collections.Counter()
measures = []
for i, m in enumerate(mes):
    text = m["mesure"] + " " + m["detail"]
    t = classify(m["code_theme"], text)
    theme_counter[t] += 1
    measures.append({
        "c": m["identifiant_candidat"], "t": t, "st": m["theme"], "n": int(m["numero"]),
        "m": m["mesure"], "d": m["detail"], "new": m["nouvelle_mesure"] == "oui",
        "w": m["etat_programme"] != "complet", "v": m["version_du"],
        "s": m["source_url"], "a": m["page_analyse"],
    })

debates = []
for did, label, theme, pat in DEBATES:
    rx = re.compile(pat, re.I)
    # Per candidate: measures whose title names the subject come first; detail-only matches
    # are kept only when the candidate has no title match, to keep the grid precise.
    by = {}
    for i, m in enumerate(measures):
        if rx.search(m["m"]):
            by.setdefault(m["c"], {"t": [], "d": []})["t"].append(i)
        elif rx.search(m["d"]):
            by.setdefault(m["c"], {"t": [], "d": []})["d"].append(i)
    cells = {c: (v["t"] or v["d"]) for c, v in by.items()}
    debates.append({"id": did, "label": label, "t": theme, "cells": cells,
                    "ids": sorted(i for v in cells.values() for i in v)})

cands = []
progs = {}
for m in mes:
    progs.setdefault(m["identifiant_candidat"], m)
for s in suivi:
    cid = s["identifiant_candidat"]
    short, col = CAND.get(cid, (s["candidat"].split()[-1], ""))
    cands.append({
        "id": cid, "name": s["candidat"], "short": short, "color": col, "party": s["parti"],
        "cand": s["candidature"], "status": s["statut_programme"], "title": s["titre_programme"],
        "date": s["publie_le"], "url": s["adresse_programme"], "format": s["format"],
        "announced": s["publication_annoncee"], "src": s["source_url"],
        "analysis": s["analyse_swipe_your_president"], "page": s["page_candidat"],
        "checked": s["verifie_le"], "analysed": cid in progs,
        "state": progs[cid]["etat_programme"] if cid in progs else "",
        "excluded": cid in EXCLUDED,
    })

json.dump({
    "themes": [{"id": t[0], "label": t[1]} for t in THEMES],
    "order": list(CAND.keys()),
    "candidates": cands, "measures": measures, "debates": debates,
}, open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

print("themes", dict(theme_counter))
for d in debates:
    c = collections.Counter(measures[i]["c"] for i in d["ids"])
    print(d["id"], len(d["ids"]), dict(c))
