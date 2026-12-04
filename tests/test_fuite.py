"""Le scanner de fuite doit trouver un secret SEME, et ne jamais confondre
une signature JWS legitime avec une fuite.

CONTRE-EPREUVE, pas juste une epreuve positive : un scanner qui ne trouve
jamais rien passe aussi ce type de controle tant qu on ne seme rien.

    python tests/test_fuite.py
"""

from __future__ import annotations

import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "tools"))

import fuite  # noqa: E402

BILAN: list[tuple[str, str, str]] = []


def _dire(etat: str, intitule: str, detail: str = "") -> None:
    BILAN.append((etat, intitule, detail))


def controle_texte_propre_ne_leve_rien() -> None:
    propre = '{"document": "neomundi.topologies.public-1", "integration": "n8n", "etat": "demontre"}'
    hits = fuite.scan_text(propre)
    _dire("FAIL" if hits else "PASS", "un texte propre ne leve aucun motif", f"{hits}" if hits else "0 hit")


def controle_email_seme_est_trouve() -> None:
    seme = '{"contact": "pilote.reel@une-entreprise-cliente.fr"}'
    hits = fuite.scan_text(seme)
    trouve = any(name == "e-mail" for name, _ in hits)
    _dire("PASS" if trouve else "FAIL", "un e-mail seme est trouve", f"{hits}")


def controle_cle_api_semee_est_trouvee() -> None:
    seme = '{"key": "ct_live_aBcDeF123456"}'
    hits = fuite.scan_text(seme)
    trouve = any(name == "api key" for name, _ in hits)
    _dire("PASS" if trouve else "FAIL", "une cle d API semee est trouvee", f"{hits}")


def controle_ip_privee_semee_est_trouvee() -> None:
    seme = '{"note": "provider ollama llama3.2:3b sur 127.0.0.1"}'
    hits = fuite.scan_text(seme)
    trouve = any(name == "private IPv4 or localhost" for name, _ in hits)
    _dire("PASS" if trouve else "FAIL", "une IP locale semee est trouvee", f"{hits}")


def controle_jws_legitime_n_est_pas_une_fuite() -> None:
    # Forme reelle d un JWS compact -- header.payload.signature, base64url.
    jws = "eyJhbGciOiJFZDI1NTE5In0.eyJwYXlsb2FkX2hhc2giOiJhYmMifQ.c2lnbmF0dXJl"
    hits = fuite.scan_text(jws)
    _dire("FAIL" if hits else "PASS", "une signature JWS compacte n est jamais lue comme une fuite", f"{hits}" if hits else "0 hit")


def controle_url_externe_hors_strict_est_ignoree_par_defaut() -> None:
    # Le defaut general (pages, catalogues) ne doit RIEN dire d un lien
    # legitime vers un tiers -- c est la lecon payee en scannant
    # docs/demo/data/integrations.json en vrai : 9 faux positifs avant ce
    # defaut.
    seme = "voir https://exfiltration.exemple-attaquant.net/x"
    hits = fuite.scan_text(seme)
    _dire("FAIL" if hits else "PASS",
          "sans --check-external-urls, une URL externe n est PAS signalee -- motif reserve aux dossiers frais",
          f"{hits}" if hits else "0 hit par defaut")


def controle_url_neomundi_n_est_pas_une_fuite_en_mode_strict() -> None:
    propre = "voir https://neomundi-io.github.io/neomundi-evidence-gateway/demo/"
    hits = fuite.scan_text(propre, check_external_urls=True)
    _dire("FAIL" if hits else "PASS", "une URL du domaine publiant n est pas une fuite externe, meme en mode strict", f"{hits}" if hits else "0 hit")


def controle_url_externe_est_trouvee_en_mode_strict() -> None:
    seme = "voir https://exfiltration.exemple-attaquant.net/x"
    hits = fuite.scan_text(seme, check_external_urls=True)
    trouve = any(name == "external URL outside the published domains" for name, _ in hits)
    _dire("PASS" if trouve else "FAIL", "en mode strict, une URL hors domaines publies est trouvee", f"{hits}")


def main() -> int:
    controle_texte_propre_ne_leve_rien()
    controle_email_seme_est_trouve()
    controle_cle_api_semee_est_trouvee()
    controle_ip_privee_semee_est_trouvee()
    controle_jws_legitime_n_est_pas_une_fuite()
    controle_url_externe_hors_strict_est_ignoree_par_defaut()
    controle_url_neomundi_n_est_pas_une_fuite_en_mode_strict()
    controle_url_externe_est_trouvee_en_mode_strict()

    for etat, intitule, detail in BILAN:
        print(f"[{etat}] {intitule}" + (f" -- {detail}" if detail else ""))
    reussis = sum(1 for e, _, _ in BILAN if e == "PASS")
    echoues = sum(1 for e, _, _ in BILAN if e == "FAIL")
    print(f"\nBILAN : {reussis} PASS, {echoues} FAIL")
    return 1 if echoues else 0


if __name__ == "__main__":
    sys.exit(main())
