"""Ingestão da CLT (Decreto-Lei 5.452/1943 consolidado) no Qdrant.

Mesmo padrão do Leia por Mim: fonte oficial do Planalto, chunking por artigo,
manifest com SHA-256. URL verificada em 2026-12-17 (HTTP 200).
"""
import csv
import hashlib
import re
import sys
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

import httpx

CORPUS_DIR = Path(__file__).resolve().parents[1] / "corpus"
FONTE = {"lei": "CLT (DL 5.452/1943)", "arquivo": "clt.txt",
         "url": "https://www.planalto.gov.br/ccivil_03/decreto-lei/del5452.htm"}


class _ExtratorHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.partes = []
        self.pular = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.pular = True

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.pular = False

    def handle_data(self, data):
        if not self.pular:
            self.partes.append(data)


def baixar() -> str:
    r = httpx.get(FONTE["url"], timeout=60, follow_redirects=True,
                  headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) "
                                         "AppleWebKit/537.36 Chrome/126.0 Safari/537.36"})
    r.raise_for_status()
    r.encoding = r.charset_encoding or "latin-1"
    p = _ExtratorHTML()
    p.feed(r.text)
    texto = re.sub(r"\n{3,}", "\n\n", "".join(p.partes))
    CORPUS_DIR.mkdir(exist_ok=True)
    (CORPUS_DIR / FONTE["arquivo"]).write_text(texto, encoding="utf-8")
    return texto


def fatiar(texto: str) -> list[dict]:
    chunks = []
    for parte in re.split(r"(?=Art\.\s*\d+)", texto):
        parte = parte.strip()
        m = re.match(r"Art\.\s*(\d+)", parte)
        if m and len(parte) > 30:
            chunks.append({"lei": FONTE["lei"], "artigo": f"art. {m.group(1)}",
                           "data_versao": date.today().isoformat(),
                           "hash": hashlib.sha256(parte.encode()).hexdigest()[:16],
                           "texto": parte[:4000]})
    return chunks


def main() -> None:
    texto = baixar()
    chunks = fatiar(texto)
    manifest = CORPUS_DIR / "manifest.csv"
    nova = not manifest.exists()
    with manifest.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if nova:
            w.writerow(["lei", "arquivo", "fonte", "data_download", "sha256", "chunks"])
        w.writerow([FONTE["lei"], FONTE["arquivo"], FONTE["url"],
                    date.today().isoformat(),
                    hashlib.sha256(texto.encode()).hexdigest(), len(chunks)])
    print(f"CLT: {len(chunks)} artigos extraídos")
    if "--offline" not in sys.argv:
        print("Carga no Qdrant: reutilizar scripts/ingerir_corpus.py do leia-por-mim "
              "ou subir via colosso_core.llm.gerar_embedding")


if __name__ == "__main__":
    main()
