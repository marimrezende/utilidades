#!/usr/bin/env python3
"""Monta o events.json público a partir de um dump da coleção "events" do painel Radar da Mari.

Uso:
    python3 tools/montar_events.py dump.json events.json

dump.json pode ser:
  - uma lista de documentos como o db_list/ArtifactData devolve: [{"id": ..., "data": {...}}, ...]
  - ou uma lista de eventos já "achatados": [{"id": ..., "title": ..., "date": ...}, ...]
  - ou um arquivo com um documento JSON por linha (formato do db_list).

O script:
  - mantém só eventos (shows, teatro, exposições, feiras); estreias de anime, mangá, jogos, livros e cinema ficam de fora;
  - tira campos pessoais (starred, gcalId, inCalendar, addedOn, radar);
  - descarta o que terminou há mais de 30 dias;
  - ordena por data e grava {"updated": "AAAA-MM-DD", "events": [...]}.
"""
import json
import re
import sys
from datetime import date, timedelta

CATEGORIAS = {"show", "teatro", "exposicao", "feira"}
CAMPOS = ["title", "date", "endDate", "time", "category", "venue", "neighborhood", "price", "url", "note", "status"]
STATUS_OK = {"esgotando", "cancelado", "adiado", "ultimos", "boato"}
DATA = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def carregar(caminho):
    texto = open(caminho, encoding="utf-8").read().strip()
    try:
        bruto = json.loads(texto)
    except json.JSONDecodeError:
        bruto = [json.loads(l) for l in texto.splitlines() if l.strip().startswith("{")]
    if isinstance(bruto, dict):
        bruto = bruto.get("events") or bruto.get("documents") or bruto.get("docs") or []
    docs = []
    for d in bruto:
        if not isinstance(d, dict):
            continue
        if isinstance(d.get("data"), dict):
            docs.append({"id": d.get("id"), **d["data"]})
        else:
            docs.append(d)
    return docs


def limpar(doc):
    if doc.get("category") not in CATEGORIAS:
        return None
    if not isinstance(doc.get("title"), str) or not DATA.match(str(doc.get("date", ""))):
        return None
    ev = {"id": str(doc.get("id") or f'{doc["date"]}-{doc["title"]}')}
    for c in CAMPOS:
        v = doc.get(c)
        if v in (None, ""):
            continue
        if c == "endDate" and not DATA.match(str(v)):
            continue
        if c == "url" and not re.match(r"^https?://", str(v), re.I):
            continue
        if c == "status" and v not in STATUS_OK:
            continue
        ev[c] = str(v)
    return ev


def main():
    if len(sys.argv) != 3:
        sys.exit("uso: montar_events.py dump.json events.json")
    hoje = date.today()
    corte = (hoje - timedelta(days=30)).isoformat()
    eventos = []
    for doc in carregar(sys.argv[1]):
        ev = limpar(doc)
        if ev and (ev.get("endDate") or ev["date"]) >= corte:
            eventos.append(ev)
    eventos.sort(key=lambda e: (e["date"], e.get("time", ""), e["title"]))
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump({"updated": hoje.isoformat(), "events": eventos}, f, ensure_ascii=False, indent=0)
        f.write("\n")
    print(f"{len(eventos)} eventos gravados em {sys.argv[2]}")


if __name__ == "__main__":
    main()
