"""Calculadora de ganho real para motoristas e entregadores de app.

O app mostra o ganho bruto; o trabalhador arca com combustível, manutenção,
depreciação do veículo e o tempo online sem corrida. O que sobra por hora
é frequentemente abaixo do salário mínimo — e quase ninguém sabe disso.

Todas as funções são puras (sem IO): mesma lógica serve ao bot e a relatórios.
"""

# Referências de custo (BRL, 2026 — parametrizáveis; o usuário pode informar os seus)
CUSTOS_PADRAO = {
    "combustivel_por_km": 0.55,     # gasolina, consumo médio popular
    "manutencao_por_km": 0.18,      # pneus, óleo, freios (rateio)
    "depreciacao_por_km": 0.22,     # perda de valor do veículo
    "celular_dados_dia": 4.00,      # rateio do plano de dados
}


def custo_por_km(custos: dict | None = None) -> float:
    c = {**CUSTOS_PADRAO, **(custos or {})}
    return c["combustivel_por_km"] + c["manutencao_por_km"] + c["depreciacao_por_km"]


def ganho_real(ganho_bruto: float, km_rodados: float, horas_online: float,
               dias: int = 1, custos: dict | None = None) -> dict:
    """Calcula o ganho líquido real por hora trabalhada.

    horas_online conta o dia inteiro ligado no app, não só as corridas —
    tempo esperando corrida é trabalho não pago.
    """
    if horas_online <= 0 or dias <= 0:
        raise ValueError("horas_online e dias devem ser positivos")
    c = {**CUSTOS_PADRAO, **(custos or {})}
    custo_km_total = km_rodados * custo_por_km(c)
    custo_fixo = c["celular_dados_dia"] * dias
    liquido = ganho_bruto - custo_km_total - custo_fixo
    horas = horas_online * dias
    return {
        "ganho_bruto": round(ganho_bruto, 2),
        "custo_km_total": round(custo_km_total, 2),
        "custo_fixo": round(custo_fixo, 2),
        "liquido": round(liquido, 2),
        "horas": round(horas, 1),
        "liquido_por_hora": round(liquido / horas, 2),
        "custo_por_km": round(custo_por_km(c), 2),
    }


def comparar_salario_minimo(liquido_por_hora: float, salario_minimo: float = 1621.00,
                            horas_mes: float = 220) -> dict:
    """Compara com o salário mínimo por hora (referência: salário/220h)."""
    sm_hora = salario_minimo / horas_mes
    return {
        "salario_minimo_hora": round(sm_hora, 2),
        "liquido_por_hora": liquido_por_hora,
        "abaixo_do_minimo": liquido_por_hora < sm_hora,
        "percentual": round(liquido_por_hora / sm_hora * 100, 1),
    }


def explicar(resultado: dict, comparacao: dict) -> str:
    """Texto simples para WhatsApp a partir dos números."""
    linha = "⚠️ abaixo" if comparacao["abaixo_do_minimo"] else "✅ acima"
    return (
        f"💰 Sua conta real:\n"
        f"• Ganho bruto: R$ {resultado['ganho_bruto']:,.2f}\n"
        f"• Custos (combustível, manutenção, depreciação): -R$ {resultado['custo_km_total']:,.2f}\n"
        f"• Sobrou: R$ {resultado['liquido']:,.2f}\n"
        f"• Por hora ligado(a): R$ {resultado['liquido_por_hora']:,.2f}\n\n"
        f"Salário mínimo por hora: R$ {comparacao['salario_minimo_hora']:,.2f} — "
        f"você está {linha} ({comparacao['percentual']:.0f}% do mínimo).\n\n"
        f"Tempo online esperando corrida também é trabalho. Guarde prints dos "
        f"seus ganhos: eles são prova em caso de desligamento injusto."
    )
