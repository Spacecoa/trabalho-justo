"""Orquestrador WhatsApp do Trabalho Justo.

Fluxos:
- Texto com números ("ganhei 150, rodei 80km, 12h") → calculadora de ganho real
  (processado em memória, nada é guardado)
- "RESCISAO" ou dados estruturados → estimativa de verbas rescisórias
  (condicionada ao reconhecimento judicial de vínculo — ver rescisao.py)
- Foto/PDF de documento → extração LLM + explicação (exige consentimento:
  contracheque pode conter dado sensível, ex.: plano de saúde, dependentes)
- Direitos do titular (LGPD, art. 18): MEUS DADOS e APAGAR

deps injetável para testes, mesmo padrão do ecossistema.
"""
import re

from colosso_core import whatsapp as core_whatsapp
from colosso_core import auditoria as core_auditoria

from trabalho import calculadora, rescisao

APP = "trabalho-justo"

SAUDACAO = (
    "Olá! Eu sou o Trabalho Justo. Posso:\n"
    "1️⃣ Calcular seu GANHO REAL de app — me mande: *ganhei X, rodei Y km, Z horas*\n"
    "2️⃣ Estimar o que você receberia *se a Justiça reconhecer vínculo* com o "
    "app — responda *RESCISAO*\n"
    "3️⃣ Ler contracheque ou carta de dispensa — envie FOTO ou PDF\n\n"
    "Informação, não aconselhamento jurídico. "
    "Privacidade: responda *MEUS DADOS* para ver o que guardo ou *APAGAR* para apagar."
)
PEDIDO_CONSENTIMENTO = (
    "Antes de ler seu documento, preciso da sua autorização: contracheques e "
    "cartas podem conter dados sensíveis (plano de saúde, dependentes). Eu uso "
    "o documento SÓ para te explicar e apago a foto logo depois da leitura.\n\n"
    "Se concorda, responda: *SIM, AUTORIZO*. Depois envie o documento de novo."
)
RESPOSTA_CONSENTIMENTO = (
    "Obrigado! Autorização registrada. Agora pode enviar a foto ou PDF."
)

RE_NUMEROS = re.compile(
    r"ganhei\s*([\d.,]+).*?rodei\s*([\d.,]+).*?(\d+)\s*(?:h|horas)",
    re.IGNORECASE | re.DOTALL)


def _float(t: str) -> float:
    return float(t.replace(".", "").replace(",", "."))


# --- Privacidade: padrões injetáveis (fail-closed sem banco) -----------------

def _tem_consentimento_padrao(numero: str) -> bool:
    try:
        return core_auditoria.tem_consentimento(APP, numero)
    except Exception:
        return False


def _consentir_padrao(numero: str) -> bool:
    try:
        return core_auditoria.consentir(APP, numero)
    except Exception:
        return False


def _consultar_padrao(numero: str) -> list[dict]:
    try:
        return core_auditoria.consultar_titular(APP, numero)
    except Exception:
        return []


def _apagar_padrao(numero: str) -> int:
    try:
        return core_auditoria.apagar_titular(APP, numero)
    except Exception:
        return 0


async def processar_mensagem(evento: dict, deps: dict | None = None) -> dict | None:
    deps = deps or {}
    enviar = deps.get("enviar",
                      lambda n, t: core_whatsapp.enviar_texto(n, t, instancia=APP))
    tem_consentimento = deps.get("tem_consentimento", _tem_consentimento_padrao)
    consentir = deps.get("consentir", _consentir_padrao)
    consultar_dados = deps.get("consultar_dados", _consultar_padrao)
    apagar_dados = deps.get("apagar_dados", _apagar_padrao)

    msg = core_whatsapp.extrair_mensagem(evento)
    if not msg or not msg["numero"]:
        return None

    texto = (msg["texto"] or "").strip()
    t = texto.upper()

    # --- Direitos do titular e consentimento ---
    if "MEUS DADOS" in t:
        dados = consultar_dados(msg["numero"])
        if not dados:
            enviar(msg["numero"],
                   "Não encontrei nenhum registro seu. As contas que você faz "
                   "aqui não ficam guardadas: são calculadas e esquecidas.")
        else:
            enviar(msg["numero"],
                   f"Encontrei {len(dados)} registro(s) de atendimento, sem seu "
                   "nome nem telefone em claro. Para apagar tudo, responda *APAGAR*.")
        return {"acao": "consulta_dados"}
    if t.startswith("APAGAR"):
        n = apagar_dados(msg["numero"])
        enviar(msg["numero"],
               f"Pronto! Apaguei {n} registro(s) e sua autorização. "
               "Se quiser usar de novo, é só recomeçar.")
        return {"acao": "dados_apagados", "registros_apagados": n}
    if "AUTORIZO" in t or t == "SIM":
        if consentir(msg["numero"]):
            enviar(msg["numero"], RESPOSTA_CONSENTIMENTO)
            return {"acao": "consentimento_dado"}
        enviar(msg["numero"], "Estou em manutenção e não consegui registrar sua "
                              "autorização. Tente de novo em alguns minutos.")
        return {"acao": "consentimento_falhou"}

    # --- Fluxo 1: calculadora de ganho real (nada é guardado) ---
    m = RE_NUMEROS.search(texto)
    if m:
        r = calculadora.ganho_real(_float(m.group(1)), _float(m.group(2)), float(m.group(3)))
        comp = calculadora.comparar_salario_minimo(r["liquido_por_hora"])
        enviar(msg["numero"], calculadora.explicar(r, comp))
        return {"acao": "ganho_real", "liquido_por_hora": r["liquido_por_hora"]}

    # --- Fluxo 2: rescisão (pede dados estruturados; nada é guardado) ---
    if t.startswith("RESCIS"):
        enviar(msg["numero"],
               "Antes da conta, o recado honesto: hoje a lei *não garante* "
               "rescisão automática para quem trabalha em app. O STF ainda não "
               "decidiu se motorista e entregador são empregados das "
               "plataformas. 13º, férias, FGTS e aviso prévio só existem *se a "
               "Justiça reconhecer o vínculo* no seu caso — e quem decide é a "
               "prova (prints de corridas, bloqueios, avaliações).\n\n"
               "Mesmo assim, vale saber o tamanho do que está em jogo. Para "
               "estimar o que você receberia *se o vínculo for reconhecido*, "
               "responda neste formato:\n"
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

    # --- Fluxo 3: documento (foto/PDF) — exige consentimento ---
    if msg["imagem_b64"] or msg["pdf_b64"]:
        if not tem_consentimento(msg["numero"]):
            enviar(msg["numero"], PEDIDO_CONSENTIMENTO)
            return {"acao": "consentimento_pendente"}  # mídia descartada
        enviar(msg["numero"], "Recebi seu documento! Estou lendo e já respondo "
                              "com a explicação.")
        return {"acao": "documento_recebido"}

    enviar(msg["numero"], SAUDACAO)
    return {"acao": "saudacao"}
