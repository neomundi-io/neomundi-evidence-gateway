"""Inspect links explicitly cited by public Station pages. No campaign calls."""
import hashlib
import re
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

STATION = "https://station.neomundi.org"

class Article(HTMLParser):
    def __init__(self):
        super().__init__()
        self.article=False
        self.title=[]
        self.h1=False
        self.href=None
        self.text=[]
        self.links={}
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=="article":
            self.article=True
        if not self.article:
            return
        if tag=="h1":
            self.h1=True
        if tag=="a":
            self.href=attrs.get("href")
            self.text=[]
    def handle_data(self,text):
        if self.h1: self.title.append(text)
        if self.href: self.text.append(text)
    def handle_endtag(self,tag):
        if tag=="article": self.article=False
        if tag=="h1": self.h1=False
        if tag=="a" and self.href:
            self.links.setdefault(self.href," ".join("".join(self.text).split()))
            self.href=None

def references(raw,page):
    a=Article()
    a.feed(raw.decode("utf-8-sig"))
    pieces=[]
    for href,label in a.links.items():
        url=urljoin(page,href)
        dest=urlsplit(url)
        if href.startswith("#") or dest.scheme!="https" or not label or dest.netloc.endswith(".hf.space"):
            continue
        if dest.netloc=="station.neomundi.org" and dest.path.startswith(("/cas-usage/","/connecteurs/")):
            continue
        key=hashlib.sha256(url.encode()).hexdigest()[:20]
        pieces.append(dict(id=key,libelle=label,url=url))
    title=" ".join("".join(a.title).split())
    if not title: raise ValueError("Titre introuvable "+page)
    return title,pieces

def importer(read,entries,station_dir=None):
    def source(path):
        return (Path(station_dir)/path).read_bytes() if station_dir else read(STATION+"/"+path)
    for folder,family,extra in [("cas-usage","usages",["01","04","shadow-ai","finrobot","consistency","simon-liu"]),("connecteurs","connecteurs",[])]:
        listing=source(folder+".html").decode("utf8")
        ids=set(re.findall(r'href="(?:/|\./)?'+folder+r'/([a-z0-9-]+)\.html',listing))
        if not ids:raise ValueError("Index Station vide : "+folder)
        ids.update(extra)
        if station_dir:
            ids.update(p.stem for p in (Path(station_dir)/folder).glob("*.html"))
        def inspect(slug):
            url=STATION+"/"+folder+"/"+slug+".html"
            raw=source(folder+"/"+slug+".html")
            title,refs=references(raw,url)
            return slug,url,title,refs,hashlib.sha256(raw).hexdigest()
        with ThreadPoolExecutor(max_workers=2) as pool:
            for slug,url,title,refs,digest in pool.map(inspect,sorted(ids)):
                if family=="usages":
                    item=dict(famille=family,id=slug,titre=title,source=url,
                              perimetre="Cas d’usage Station. Chaque lien renvoie à la pièce ou à la documentation citée sur la fiche.")
                    entries.append(item)
                else:
                    aliases={e["id"]:e for e in entries if e["famille"]==family}
                    key=slug if slug in aliases else slug.replace("-opentelemetry","-via-opentelemetry").replace("-litellm","-via-litellm")
                    if key not in aliases:
                        if slug != "microsoft-pyrit":
                            raise ValueError("Connecteur sans correspondance : "+slug)
                        item=dict(famille=family,id=slug,titre=title,source=url,
                                  perimetre="Évaluation des réponses de la cible. Relevé du 30 décembre.",
                                  pieces=[r["url"] for r in refs])
                        entries.append(item)
                    else:
                        item=aliases[key]
                item.update(fiche_station=url,empreinte_fiche=digest,references_station=refs)

