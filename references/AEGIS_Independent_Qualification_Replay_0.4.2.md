INDEPENDENT QUALIFICATION — REPLAY REPORT
Replayed by: Farzad Abbasi (AEGIS), independent of NeoMundi
Date: 2026-11-30

Subject: neomundi-evidence-verify 0.4.2 (protocole 1.0.0-rc.1, corpus 1.3.0)
Platform: Windows, Python 3.12.0; clean venv; installed with [attestations].
A --no-deps install also runs; doctor names each absence's cost (cryptography
absent -> attest NOT TESTED, never PASS; opentimestamps absent -> timestamp
NOT TESTED on PENDING/BITCOIN). No network call, no key, no private access.
Package anchor (index-published digest): wheel
ea727289a3a7472f619874962645279759927c4cbebbea8ad33a86ff6cb08a64 (128683 B);
sdist f03f0b6d576f5e2c0200f53b4142cf4b2e82344741f0ea0e1ae9b2d12f3a641a (163946 B).
Wheel not byte-reproducible; the index digest is the anchor, as declared.
Repository: annotated tag v0.4.2 (tag object
4c21ce3d573abe5d36dcb0eceeb0f5c42b02b8d76) -> commit
5cec57a690c291a5e7fc055c9264a0ebffe30b46.

Controls replayed, all matching the protocol's stated expectations:
1. Frozen corpus integrity: SHA256SUMS 172/172 OK, 0 failed.
2. Conformance run: 40 PASS, 10 AMBIGUOUS; code-vs-verdict discrepancies on
   concordant verdicts = 0. The 10 AMBIGUOUS are contract-undecided cases,
   each listed with its reason.
3. Contractual exit codes: A-05 valid -> 0 (zero [FAIL]); D-10 member-tampered
   -> 1 (16 PASS, 1 FAIL, 4 NOT TESTED); A-05 --strict -> 2 (17 PASS, 0 FAIL,
   4 NOT TESTED; named missing guarantee "empreintes des entrees rejouees";
   no verdict changed, only the exit code); absent.zip -> 4 with no BILAN line.
   Every code agrees with its printed output.
4. Published pack, --strict, jwks + detached attestation + trust store fetched
   from separate origins: 15 PASS, 0 FAIL, 2 NOT TESTED, exit 0;
   "MODE STRICT : toutes les garanties requises sont demontrees."
   The 2 NOT TESTED = legal review of the 30 mappings (0/30) and absence of a
   trusted clock / external anchor. Neither can become PASS by re-running.
5. Key-free observation check: GET /v1/rgc/verify/17a0007a-067e-4b48-ab12-037a96548156
   -> valid / payload_hash_match / signature_valid = true,
   key_id neomundi-rgc-2026-01, verified_at 2026-11-30T11:22:12Z.
6. Nothing supplied, no --strict: 13 PASS, 0 FAIL, 4 NOT TESTED, exit 0;
   machine report does_not_establish = 6 entries (computed; 4 when fully
   demonstrated). Confirms exit 0 does not mean demonstrated.
7. Falsification (10 observations removed, every declared count repaired,
   internal checksums recomputed): without anchor -> 14 PASS, 0 FAIL,
   3 NOT TESTED, exit 0 (forgery invisible); with anchor + trust + --strict ->
   14 PASS, 1 FAIL, 2 NOT TESTED, exit 1, [FAIL] ancrage au niveau du dossier,
   item signatures 238/238 still valid, MODE STRICT defers to the failed
   control. The per-item vs collection distinction reproduces exactly.
8. Artefact digests recomputed on downloaded bytes: zip
   9912647a59df83b0ecf9969c216e4e4e244fc3b5005a9e51b94a3fe2477d0d1d, jws
   6afe2787dc11d30651e51a7a9d9e8b80db33e613d7cb0746072e690c26e9367c, trust-store
   dac94e8ad4baf0a48fe94b8006a238d970d242cdc52b8d9dd51294777751598d;
   manifest reconciliation 7 declared / 7 OK.

Disagreements / findings: NONE. No exit code disagreed with its output; no
control disappeared between versions.

Platform substitutions (declared): on Windows, sha256sum was replaced by an
equivalent Python SHA-256 reconciliation (172/172), and certutil -hashfile was
used for artefact digests. All other commands verbatim per the protocol.

Scope of what this replay establishes: integrity and authenticity of the
composition and of individual records, as declared. NOT exhaustiveness, NOT
origin/date beyond declared, NOT truth of any answer, NOT legal validity of
the mappings, NOT compliance or certification. The signing identity declares
legal_capacity_to_attest: experimental.