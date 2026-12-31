"""Build the public evidence index from versioned publications. Run from repository root."""
import hashlib
from sources_station import importer
import json
import re
import sys
import unicodedata
from datetime import datetime, timezone
from functools import lru_cache
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen

LAB = Path("huggingface/evidence-lab")
PINS = json.loads((LAB / "catalogue-sources.json").read_text("utf-8"))
BASE = "https://raw.githubusercontent.com/"
DOSSIER = BASE + "neomundi-io/neomundi-evidence-gateway/" + PINS["dossier"] + "/docs/"
EDITIONS = BASE + "neomundi-io/neomundi-ai-observatory/" + PINS["journal"] + "/data/journal-campagnes/"
entries = []

@lru_cache(maxsize=256)
def read(url):
    with urlopen(url, timeout=30) as r:
        data = r.read(40_000_001)
    if len(data) > 40_000_000:
        raise ValueError("Source trop volumineuse")
    return data

def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii","ignore").decode().lower()
    return re.sub("[^a-z0-9]+","-",s).strip("-")

class Rows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.row = self.cell = None
        self.rows = []
        self.links = []
    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row, self.links = [], []
        if tag in ("td","th") and self.row is not None:
            self.cell = []
        if tag == "a" and self.cell is not None:
            href=dict(attrs).get("href","")
            if not href.startswith("https://neomundi-research-ai-evidence-lab.static.hf.space/"):
                self.links.append(href)
    def handle_data(self, data):
        if self.cell is not None and data.strip() != "Voir les preuves et les contrôles disponibles":
            self.cell.append(data)
    def handle_endtag(self, tag):
        if tag in ("td","th") and self.cell is not None:
            self.row.append(" ".join(" ".join(self.cell).split()))
            self.cell = None
        if tag == "tr" and self.row:
            self.rows.append((self.row, self.links))
            self.row = None

def page(name):
    return read(DOSSIER + name + "/index.fr.html").decode("utf-8")

def record(group, key, label, source, scope, **fields):
    item = dict(famille=group, id=key, titre=label, source=source, perimetre=scope)
    item.update(fields)
    entries.append(item)

def dossier():
    for item in json.loads(read(DOSSIER+"data/capabilities.json"))["capacites"]:
        record("capacites",item["id"],item["libelle"],DOSSIER+"data/capabilities.json",
               item["qualification"]+" · "+" ".join(item["limites"]))
    for item in json.loads(read(DOSSIER+"data/topologies.json"))["topologies"]:
        qual=item["etat_de_qualification"]
        record("interoperabilite",item["id"],item["libelle"],DOSSIER+"data/topologies.json",
               qual["etat"]+" · "+qual["perimetre"], constat=item["preuves"])
    for family, name in [("qualites","metrology"),("connecteurs","overview")]:
        html=page(name)
        if name=="overview":
            html=html.split('id="avec-sans"',1)[1]
        parser=Rows()
        parser.feed(html.split("<tbody>",1)[1].split("</tbody>",1)[0])
        for cells,links in parser.rows:
            evidence=[url for url in links if url.startswith("https://")]
            record(family,slug(cells[0]),cells[0],DOSSIER+name+"/index.fr.html",
                   " ".join(cells[2:] if family=="qualites" else cells[-1:]), pieces=evidence)
    html=page("guarantees")
    for key, title in re.findall(r'<section[^>]* id="(INV-[^"]+)".*?<h2>(.*?)</h2>',html,re.S):
        record("garanties",key,title,DOSSIER+"guarantees/index.fr.html",
               "Exigence et limites dans la section "+key+". Le registre décrit les vérifications déjà menées.")
    pin=json.loads((LAB/"PINNED.json").read_text("utf8"))
    record("provenance","corpus-conformite","Intégrité d’une archive intacte et d’une archive altérée",
           pin["base_url"]+"/"+pin["commit"]+"/verifier/conformance/SHA256SUMS",
           "Deux archives du corpus de conformité. Les contrôles ignorés sont indiqués par le vérificateur.",
           )

def inventory(cid,day,primary):
    if primary["etat"] == "accès autorisé":
        return "Copie figée conservée sous accès autorisé. Son contenu reste non vérifié par le Lab public."
    if primary["etat"] != "concordante":
        return "Les octets utilisés pour le bulletin ne sont pas confirmés à cette adresse. Le contenu actuellement servi ne peut pas les remplacer."
    raw=read(primary["url"]).decode("utf-8-sig")
    if "/octopus-jours/" in primary.get("origine",primary["url"]):
        raw="\n".join(line for line in raw.splitlines() if not line.startswith("//"))
    try:
        doc=json.loads(raw)
    except ValueError:
        return "Empreinte contrôlée. Le format de cette projection ne dispose pas encore de lecteur dans le Lab."
    if isinstance(doc,list):
        rows=[r for r in doc if r.get("date")==day]
    elif "observations" in doc:
        rows=doc["observations"]
    elif "entries" in doc:
        rows=[r for r in doc["entries"] if r.get("utc","")[:10]==day]
        if rows and "raw_squid" in rows[0]:
            return f"{sum(bool(r.get('raw_squid')) for r in rows)} relevé(s) sur {len(rows)} contiennent des lignes du journal Squid pour la date."
        return f"{len(rows)} relevé(s) daté(s) dans la projection. La présence des fichiers de sortie originaux exige un contrôle séparé."
    elif "lots" in doc:
        lots=[r for r in doc["lots"] if r.get("date")==day]
        return f"{len(lots)} lot(s) pour la date. La disponibilité des sorties originales ne se déduit pas de leurs empreintes."
    else:
        return "Projection référencée. Aucune vérification du contenu original pour ce format."
    count=sum(isinstance(r.get("response_text"),str) and bool(r["response_text"].strip()) for r in rows)
    return f"{count} textes de réponse non vides sur {len(rows)} enregistrements du périmètre. Un texte publié peut être une restitution du fournisseur."

def campaigns():
    for day, ids in json.loads(read(EDITIONS+"index.json"))["editions"].items():
        for cid in ids:
            url=EDITIONS+cid+"/"+day+".json"
            edition=json.loads(read(url))
            assert edition["id"]==cid and edition["day"]["date"]==day
            checks=[]
            for src in edition["evidence"]["sources"]:
                link=src["url"]
                if not link.startswith(("https://station.neomundi.org/","https://assistant.neomundi.io/static/","https://raw.githubusercontent.com/neomundi-io/")):
                    raise ValueError("Source non reconnue "+link)
                expected=src["sha256"]
                assert re.fullmatch("[0-9a-f]{64}",expected)
                frozen=src.get("frozen")
                origin=link
                if frozen is not None:
                    if frozen["sha256"]!=expected or type(frozen["bytes"]) is not int or frozen["bytes"]<0:
                        raise ValueError("Métadonnées de gel incohérentes")
                    if frozen["access"]=="authorized":
                        checks.append(dict(url=origin,attendue=expected,lue=None,etat="accès autorisé",motif=frozen["reason"]))
                        continue
                    if frozen["access"]!="public":
                        raise ValueError("Accès à la copie inconnu")
                    link=EDITIONS+"pieces/"+expected+".bin"
                try:
                    raw=read(link)
                    actual=hashlib.sha256(raw).hexdigest()
                    if frozen and actual==expected and len(raw)!=frozen["bytes"]:
                        raise ValueError("Taille de la copie incohérente")
                    state="concordante" if actual==expected else "différente"
                except OSError:
                    actual=None
                    state="inaccessible"
                checks.append(dict(url=link,attendue=expected,lue=actual,etat=state,origine=origin) if frozen else dict(url=link,attendue=expected,lue=actual,etat=state))
            extra={}
            rule=controls().get("campagnes/"+cid+"/"+day,{}).get("regle")
            if rule:
                assert rule in ("mention-70","formulaire-rsa") and len(checks)==1
                archive=checks[0]["url"].replace("/archives-publiques-quotidiennes/","/"+PINS["archives"]+"/")
                assert PINS["archives"] in archive and hashlib.sha256(read(archive)).hexdigest()==checks[0]["attendue"]
                extra=dict(archive=archive,attendu=edition["day"]["count"],jour=day)
            record("campagnes",cid+"/"+day,edition["day"]["fr"]["caption"],url,
                   cid+" · "+day,empreintes=checks,contenu=inventory(cid,day,checks[0]) if checks else "Aucune pièce référencée.",**extra)

def controls():
    return json.loads((LAB/"catalogue-controles.json").read_text("utf8"))

def apply_journeys(items):
    journeys = json.loads(Path(__file__).with_name("catalogue-parcours.json").read_text("utf8"))
    by_key = {i["famille"] + "/" + i["id"]: i for i in items}
    required = {key for key in by_key if key.startswith(("usages/", "connecteurs/"))}
    if set(journeys) != required:
        raise ValueError("Parcours à réconcilier : " + str(sorted(required ^ set(journeys))))
    for key, journey in journeys.items():
        by_key[key]["parcours"] = journey
    crew = by_key["interoperabilite/TOPO-CREWAI-FOURNISSEUR-REEL"]
    crew["perimetre"] = ("La matrice historique du 3 décembre précède l’essai du 11 décembre. "
                        "Trois appels réels ont depuis été mesurés et relus. "
                        "Le contrôle autonome du contrat RGC sur cette topologie reste à démontrer.")
    crew["parcours"] = journeys["connecteurs/crewai"]


def validate(items):
    mapping=controls()
    ids={i["famille"]+"/"+i["id"] for i in items}
    assert set(mapping)<=ids
    assert {i["famille"] for i in items}=={"usages","campagnes","qualites","capacites","garanties","interoperabilite","connecteurs","provenance"}
    assert items and len({(i["famille"],i["id"]) for i in items})==len(items)
    for i in items:
        assert all(i[k] for k in ("titre","source","perimetre"))
        assert i["source"].startswith("https://")
        if "references_station" in i:
            refs=i["references_station"]
            assert re.fullmatch("[0-9a-f]{64}",i["empreinte_fiche"])
            assert len({r["id"] for r in refs})==len(refs)
            for r in refs:
                assert r["libelle"] and r["url"].startswith("https://")
                assert r["id"]==hashlib.sha256(r["url"].encode()).hexdigest()[:20]
        paths=mapping.get(i["famille"]+"/"+i["id"],{})
        assert set(paths)<={"regle","verifier","contre","protocole","originaux"}
        for k in ("verifier","contre","protocole","originaux"):
            assert i.get(k)==paths.get(k)
            if k in i:
                assert Path(i[k]).name==i[k] and (LAB/i[k]).is_file()
        for c in i.get("empreintes",[]):
            if c["etat"]=="accès autorisé":
                assert c["lue"] is None and c["motif"]
                continue
            assert c["etat"]==("inaccessible" if c["lue"] is None else "concordante" if c["attendue"]==c["lue"] else "différente")

if __name__=="__main__":
    path=LAB/"catalogue.json"
    if "--check" in sys.argv:
        index=json.loads(path.read_text("utf8"))
        assert index["sources"]==PINS
        validate(index["entrees"])
    else:
        dossier()
        campaigns()
        importer(read,entries,sys.argv[sys.argv.index("--station-dir")+1] if "--station-dir" in sys.argv else None)
        mapping=controls()
        for item in entries:
            item.update(mapping.get(item["famille"]+"/"+item["id"],{}))
        apply_journeys(entries)
        validate(entries)
        path.write_text(json.dumps(dict(schema=1,controle=datetime.now(timezone.utc).isoformat(),sources=PINS,entrees=entries),ensure_ascii=False,indent=2)+"\n","utf8")



