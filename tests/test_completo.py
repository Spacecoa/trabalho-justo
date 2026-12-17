"""Testes de rescisão, RAG CLT e orquestrador (tudo mockado).

Uso: python tests/test_completo.py
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, "/mnt/agents/output/colosso-core")  # dev local; em produção, pip install

from trabalho import rescisao, rag_clt
from trabalho.orquestrador import processar_mensagem

PNG_B64 = ("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJ"
           "AAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==")


def evento(texto=None, imagem=False):
    msg = {}
    if texto:
        msg["conversation"] = texto
    if imagem:
        msg["imageMessage"] = {"base64": PNG_B64}
    return {"event": "messages.upsert",
            "data": {"key": {"remoteJid": "5511@s.whatsapp.net", "fromMe": False},
                     "message": msg}}


def teste_rescisao():
    # 2 anos e 6 meses, salário 2500, FGTS 8000
    r = rescisao.rescisao_sem_justa_causa(2500, 30, 8000)
    assert r["aviso_previo_dias"] == 36            # 30 + 3*2
    assert r["multa_fgts_40"] == 3200.00
    assert r["decimo_proporcional"] == round(2500 * 6 / 12, 2)
    assert r["total_estimado"] > 0 and r["fundamentos"]
    texto = rescisao.explicar(r, 2500)
    assert "Defensoria" in texto and "não aconselhamento jurídico" in texto
    print("OK  rescisao: aviso progressivo, FGTS 40% e proporcionais corretos")


def teste_rescisao_teto():
    assert rescisao.aviso_previo_dias(30) == 90    # teto legal
    print("OK  rescisao: teto de 90 dias respeitado")


def teste_rag_checar_citacoes():
    trechos = [{"lei": "CLT (DL 5.452/1943)", "artigo": "art. 487", "texto": "..."}]
    assert rag_clt.checar_citacoes("Conforme CLT, art. 487, ...", trechos)["ok"]
    r = rag_clt.checar_citacoes("Pela CLT, art. 999, você ganha tudo.", trechos)
    assert not r["ok"] and r["citacoes_sem_respaldo"]
    print("OK  rag_clt: citação de artigo inexistente na CLT bloqueada")


def teste_bot_ganho_real():
    enviadas = []
    r = asyncio.run(processar_mensagem(
        evento("ganhei 150, rodei 80 km, 12 horas hoje"),
        {"enviar": lambda n, t: enviadas.append(t)}))
    assert r["acao"] == "ganho_real" and "Sua conta real" in enviadas[0]
    print("OK  orquestrador: texto livre -> ganho real calculado")


def teste_bot_rescisao_fluxo():
    enviadas = []
    r1 = asyncio.run(processar_mensagem(evento("RESCISAO"),
                                        {"enviar": lambda n, t: enviadas.append(t)}))
    assert r1["acao"] == "rescisao_pediu_dados"
    assert "não garante" in enviadas[0] and "vínculo" in enviadas[0]  # honestidade jurídica
    r2 = asyncio.run(processar_mensagem(
        evento("salario 2500, tempo 26 meses, fgts 8000"),
        {"enviar": lambda n, t: enviadas.append(t)}))
    assert r2["acao"] == "rescisao_calculada" and "rescisão" in enviadas[1]
    assert "SE a Justiça reconhecer" in enviadas[1]  # condição do vínculo explícita
    print("OK  orquestrador: fluxo rescisão em 2 passos")


def teste_bot_documento_e_saudacao():
    enviadas = []
    # sem consentimento: documento é descartado com pedido de autorização
    r = asyncio.run(processar_mensagem(
        evento(imagem=True),
        {"enviar": lambda n, t: enviadas.append(t),
         "tem_consentimento": lambda n: False}))
    assert r["acao"] == "consentimento_pendente" and "AUTORIZO" in enviadas[0]
    # com consentimento: documento aceito
    r = asyncio.run(processar_mensagem(
        evento(imagem=True),
        {"enviar": lambda n, t: enviadas.append(t),
         "tem_consentimento": lambda n: True}))
    assert r["acao"] == "documento_recebido" and "lendo" in enviadas[1]
    asyncio.run(processar_mensagem(evento("oi"),
                                   {"enviar": lambda n, t: enviadas.append(t)}))
    assert "Trabalho Justo" in enviadas[2]
    print("OK  orquestrador: consentimento p/ documento, aceite e saudação")


def teste_bot_direitos_titular():
    enviadas = []
    deps = {"enviar": lambda n, t: enviadas.append(t),
            "consentir": lambda n: True,
            "consultar_dados": lambda n: [],
            "apagar_dados": lambda n: 0}
    r = asyncio.run(processar_mensagem(evento("SIM, AUTORIZO"), deps))
    assert r["acao"] == "consentimento_dado"
    r = asyncio.run(processar_mensagem(evento("MEUS DADOS"), deps))
    assert r["acao"] == "consulta_dados" and "não ficam guardadas" in enviadas[1]
    r = asyncio.run(processar_mensagem(evento("APAGAR"), deps))
    assert r["acao"] == "dados_apagados" and "Apaguei 0" in enviadas[2]
    print("OK  orquestrador: consentimento, MEUS DADOS e APAGAR (art. 18)")


if __name__ == "__main__":
    teste_rescisao()
    teste_rescisao_teto()
    teste_rag_checar_citacoes()
    teste_bot_ganho_real()
    teste_bot_rescisao_fluxo()
    teste_bot_documento_e_saudacao()
    teste_bot_direitos_titular()
    print("\nTodos os testes completos passaram.")
