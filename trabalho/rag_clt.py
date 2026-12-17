"""RAG sobre a CLT: busca artigos no Qdrant e checa citações.

Mesmo padrão do Leia por Mim: o gerador só pode afirmar o que estiver nos
trechos; a checagem exige lei E artigo presentes no corpus recuperado.
"""
import os
import re

from colosso_core.llm import gerar_embedding

QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
COLECAO = os.getenv("QDRANT_COLLECTION", "corpus_clt")


def recuperar(consulta: str, top_k: int = 5, qdrant=None) -> list[dict]:
    """Busca artigos da CLT. `qdrant` injetável para testes."""
    if qdrant is None:
        from qdrant_client import QdrantClient
        qdrant = QdrantClient(url=QDRANT_URL)
    vetor = gerar_embedding(consulta)
    hits = qdrant.query_points(collection_name=COLECAO, query=vetor,
                               limit=top_k, with_payload=True)
    return [{**h.payload, "score": h.score} for h in hits.points]


def extrair_citacoes(texto: str) -> list[str]:
    padrao = r"(?:CLT|Lei|Decreto|CF)\s*,?\s*(?:n?[ºo]?\s*[\d./-]+\s*,?\s*)?art(?:igo)?\.?\s*\d+"
    return re.findall(padrao, texto, flags=re.IGNORECASE)


def checar_citacoes(explicacao: str, trechos: list[dict]) -> dict:
    """Cada citação precisa ter artigo correspondente no corpus recuperado."""
    artigos_corpus = set()
    for t in trechos:
        m = re.findall(r"\d+", t.get("artigo") or "")
        if m:
            artigos_corpus.add(m[0])
    sem_respaldo = []
    for cit in extrair_citacoes(explicacao):
        art = re.findall(r"\d+", re.split(r"art", cit, flags=re.IGNORECASE)[-1])
        if not art or art[0] not in artigos_corpus:
            sem_respaldo.append(cit)
    return {"ok": not sem_respaldo, "citacoes_sem_respaldo": sem_respaldo,
            "explicacao": explicacao}
