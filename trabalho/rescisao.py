"""Cálculo de verbas rescisórias (dispensa sem justa causa).

ATENÇÃO JURÍDICA (verificado em dez/2026): para trabalhadores de aplicativo,
essas verbas NÃO são automáticas. Não há lei que reconheça vínculo de emprego
com as plataformas (PLP 12/2024 parado na Câmara; PLP 152/2025 não votado) e
o STF ainda não julgou o Tema 1.291. 13º, férias, FGTS e aviso prévio só são
devidos SE a Justiça reconhecer o vínculo no caso concreto (arts. 2º e 3º da
CLT — subordinação, inclusive algorítmica, art. 6º, parágrafo único).
Este módulo estima o valor EM JOGO caso o vínculo seja reconhecido.

Referências CLT (estáveis): aviso prévio 30 dias + 3 dias por ano trabalhado
(art. 487), teto 90 dias; multa de 40% do FGTS (art. 18, §1º Lei 8.036/90);
férias proporcionais + 1/3 constitucional; 13º proporcional (Lei 4.090/62).

Funções puras; valores aproximados para orientação — não substituem contador
ou advogado. Sempre informar isso ao usuário.
"""


def aviso_previo_dias(anos_trabalhados: int) -> int:
    """30 dias + 3 por ano, teto de 90 dias (art. 487, §1º, CLT)."""
    return min(30 + 3 * max(anos_trabalhados, 0), 90)


def rescisao_sem_justa_causa(salario: float, meses_trabalhados: int,
                             saldo_fgts: float) -> dict:
    """Estimativa das verbas na dispensa sem justa causa.

    meses_trabalhados: tempo total de casa (proporcionais calculados sobre o
    ano em curso: meses % 12).
    """
    if salario <= 0 or meses_trabalhados < 0 or saldo_fgts < 0:
        raise ValueError("valores inválidos")
    anos = meses_trabalhados // 12
    meses_ano = meses_trabalhados % 12

    aviso = salario * aviso_previo_dias(anos) / 30
    decimo = salario * meses_ano / 12
    ferias = salario * meses_ano / 12
    terco_ferias = ferias / 3
    multa_fgts = saldo_fgts * 0.40
    total = aviso + decimo + ferias + terco_ferias + multa_fgts

    return {
        "aviso_previo": round(aviso, 2),
        "aviso_previo_dias": aviso_previo_dias(anos),
        "decimo_proporcional": round(decimo, 2),
        "ferias_proporcionais": round(ferias + terco_ferias, 2),
        "multa_fgts_40": round(multa_fgts, 2),
        "total_estimado": round(total, 2),
        "fundamentos": [
            "CLT, art. 487 (aviso prévio)",
            "Lei 8.036/90, art. 18, §1º (multa 40% FGTS)",
            "CF, art. 7º, XVII (1/3 de férias)",
            "Lei 4.090/62 (13º proporcional)",
        ],
    }


def explicar(r: dict, salario: float) -> str:
    """Texto simples para WhatsApp."""
    return (
        f"⚠️ *Antes de tudo:* 13º, férias, FGTS e aviso prévio só são devidos "
        f"SE a Justiça reconhecer *vínculo de emprego* com o app (arts. 2º e 3º "
        f"da CLT). Hoje isso não é automático — o STF ainda não decidiu.\n\n"
        f"📋 Se o vínculo for reconhecido, a estimativa da rescisão (sem justa causa) é:\n"
        f"• Aviso prévio ({r['aviso_previo_dias']} dias): R$ {r['aviso_previo']:,.2f}\n"
        f"• 13º proporcional: R$ {r['decimo_proporcional']:,.2f}\n"
        f"• Férias + 1/3: R$ {r['ferias_proporcionais']:,.2f}\n"
        f"• Multa de 40% do FGTS: R$ {r['multa_fgts_40']:,.2f}\n"
        f"• Total estimado: R$ {r['total_estimado']:,.2f}\n\n"
        f"O que decide o caso é a prova: guarde prints de corridas, bloqueios, "
        f"metas e avaliações. E contribua com o INSS como autônomo ou MEI — é a "
        f"proteção que existe hoje. Confirme tudo com o sindicato da sua "
        f"categoria ou a Defensoria Pública (gratuita). "
        f"Isto é informação, não aconselhamento jurídico."
    )
