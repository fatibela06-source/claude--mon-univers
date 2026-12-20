"""Serveur autoritaire MON UNIVERS (domaine pur, sans I/O).

Principes : CP-05 (aucun chat libre), CP-06 (le client propose, le serveur dispose),
CP-07 (validation parentale), CP-09 (récompenses permanentes et idempotentes).
La couche HTTP (FastAPI) et PostgreSQL se brancheront sur ces services sans changer les règles.
"""
