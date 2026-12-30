"""Check the frozen replay ledger against the public matrix before publishing it."""
import json
from pathlib import Path
from collections import Counter

root=Path(__file__).resolve().parents[1]
lab=root/"huggingface/evidence-lab"
matrix=json.loads((root/"docs/data/capabilities.json").read_bytes())["capacites"]
report=json.loads((lab/"rejeu-capacites.json").read_bytes())
rows=report["capacites"]
assert len(rows)==len(matrix) and {r["id"] for r in rows}=={r["id"] for r in matrix}
for row in rows:
    states=Counter(t["etat"] for t in row["temoins"])
    assert set(states)<={"confirmé","ambigu","non rejoué","écart","révisé"}
    if row["etat"]=="tous les témoins confirmés":
        assert set(states)=={"confirmé"}
    if row["etat"]=="sans témoin":
        assert not row["temoins"]
    for witness in row["temoins"]:
        assert witness["nom"] and witness["portee"] and witness["limite"]
        if witness["type"]=="contrat_servi":
            assert len(witness["empreinte"])==64 and witness["pointeur"].startswith("/")
print(len(rows),"capacités,",sum(len(r["temoins"]) for r in rows),"témoins")
