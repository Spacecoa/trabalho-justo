"""Leitor de documentos de trabalho (contracheque, dispensa, contrato).

Mesmo padrão do Leia por Mim: LLM extrai campos (JSON estrito via colosso-core),
RAG sobre a CLT fundamenta, checagem de citações antes de responder.
"""
from pathlib import Path

from pydantic import BaseModel

from colosso_core import llm

PROMPT_PATH = Path(__file__).resolve().parents[1] / "prompts" / "extracao_trabalho.txt"

TIPOS_VALIDOS = {"contracheque", "dispensa", "contrato", "acordo", "outro"}


class DocumentoTrabalho(BaseModel):
    tipo: str | None = None            # contracheque | dispensa | contrato | acordo | outro
    salario_bruto: float | None = None
    descontos: list[str] = []
    data_documento: str | None = None
    empresa: str | None = None
    observacoes: str | None = None


def extrair_campos(texto_bruto: str, llm_fn=None) -> DocumentoTrabalho:
    """Extrai campos do documento via LLM (JSON estrito + retentativa)."""
    prompt = PROMPT_PATH.read_text(encoding="utf-8")
    dados = llm.gerar_json(f"{prompt}\n\nDOCUMENTO:\n{texto_bruto}",
                           **({"cliente": llm_fn} if llm_fn else {}))
    doc = DocumentoTrabalho(**dados)
    if doc.tipo and doc.tipo not in TIPOS_VALIDOS:
        doc.tipo = "outro"
    return doc
