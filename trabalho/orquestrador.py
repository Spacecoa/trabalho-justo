"""Orquestrador WhatsApp do Trabalho Justo.

Fluxos:
- Texto com números ("ganhei 150, rodei 80km, 12h") → calculadora de ganho real
- "RESCISAO" ou documento de dispensa → cálculo de verbas (pergunta dados)
- Foto/PDF de documento → extração LLM + explicação (RAG CLT na fase 2)

deps injetável para testes, mesmo padrão do ecossistema.
"""
import re

from colosso_core import whatsapp as core_whatsapp

from trabalho import calculadora, rescisao

SAUDACAO = (
    "Olá! Eu sou o Trabalho Justo. Posso:\n"
    "1️⃣ Calcular seu GANHO REAL de app — me mande: *ganhei X, rodei Y km, Z horas*\n"
    "2️⃣ Estimar sua RESCISÃO — responda *RESCISAO*\n"
    "3️⃣ Ler contracheque ou carta de dispensa — envie FOTO ou PDF\n"
    "Informação, não aconselhamento jurídico."
)

RE_NUMEROS = re.compile(
    r"ganhei\s*([\d.,]+).*?rodei\s*([\d.,]+).*?(\d+)\s*(?:h|horas)",
    re.IGNORECASE | re.DOTALL)


def _float(t: str) -> float:
    return float(t.replace(".", "").replace(",", "."))


async def processar_mensagem(evento: dict, deps: dict | None = None) -> dict | None:
    deps = deps or {}
    enviar = deps.get("enviar",
                      lambda n, t: core_whatsapp.enviar_texto(n, t, instancia="trabalho-justo"))
    msg = core_whatsapp.extrair_mensagem(evento)
    if not msg or not msg["numero"]:
        return None

    texto = (msg["texto"] or "").strip()

    # Fluxo 1: calculadora de ganho real
    m = RE_NUMEROS.search(texto)
    if m:
        r = calculadora.ganho_real(_float(m.group(1)), _float(m.group(2)), float(m.group(3)))
        comp = calculadora.comparar_salario_minimo(r["liquido_por_hora"])
        enviar(msg["numero"], calculadora.explicar(r, comp))
        return {"acao": "ganho_real", "liquido_por_hora": r["liquido_por_hora"]}

    # Fluxo 2: rescisão (pede dados estruturados)
    if texto.upper().startswith("RESCIS"):
        enviar(msg["numero"],
               "Para estimar sua rescisão, responda neste formato:\n"
               "*salario X, tempo Y meses, fgts Z*\n"
               "Ex.: salario 2500, tempo 26 meses, fgts 8000")
        return {"acao": "rescisao_pediu_dados"}
    m = re.search(r"salario\s*([\d.,]+).*?tempo\s*(\d+).*?fgts\s*([\d.,]+)",
                  texto, re.IGNORECASE | re.DOTALL)
    if m:
        r = rescisao.rescisao_sem_justa_causa(_float(m.group(1)),
                                              int(m.group(2)), _float(m.group(3)))
        enviar(msg["numero"], rescisao.explicar(r, _float(m.group(1))))
        return {"acao": "rescisao_calculada", "total": r["total_estimado"]}

    # Fluxo 3: documento (foto/PDF) — extração via LLM na fase 2 do bot
    if msg["imagem_b64"] or msg["pdf_b64"]:
        enviar(msg["numero"], "Recebi seu documento! Estou lendo e já respondo "
                              "com a explicação.")
        return {"acao": "documento_recebido"}

    enviar(msg["numero"], SAUDACAO)
    return {"acao": "saudacao"}
