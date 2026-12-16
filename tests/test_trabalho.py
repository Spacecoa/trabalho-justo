"""Testes do Trabalho Justo (calculadora pura + documento com LLM mockado).

Uso: python tests/test_trabalho.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from trabalho import calculadora
from trabalho.documento import extrair_campos


def teste_ganho_real():
    # entregador: R$ 150 bruto/dia, 80 km, 12h online
    r = calculadora.ganho_real(150.0, 80, 12)
    esperado_custo_km = 80 * (0.55 + 0.18 + 0.22)   # 76,00
    assert r["custo_km_total"] == esperado_custo_km
    assert r["liquido"] == round(150 - 76 - 4, 2)   # 70,00
    assert r["liquido_por_hora"] == round(70 / 12, 2)
    print("OK  calculadora: custos descontados, líquido/hora correto")


def teste_abaixo_do_minimo():
    r = calculadora.ganho_real(150.0, 80, 12)
    comp = calculadora.comparar_salario_minimo(r["liquido_por_hora"])
    assert comp["abaixo_do_minimo"] is True  # ~5,83/h vs ~7,37/h
    texto = calculadora.explicar(r, comp)
    assert "abaixo" in texto and "prints" in texto
    print("OK  calculadora: comparação com mínimo e texto de orientação")


def teste_custos_personalizados():
    r = calculadora.ganho_real(200.0, 50, 10, custos={"combustivel_por_km": 0.30})
    assert r["custo_por_km"] == 0.30 + 0.18 + 0.22
    print("OK  calculadora: custos do usuário sobrescrevem o padrão")


def teste_validacao():
    try:
        calculadora.ganho_real(100, 50, 0)
        assert False
    except ValueError:
        print("OK  calculadora: horas zero rejeitadas")


def teste_documento_llm_mock():
    class ClienteFalso:
        def post(self, url, json=None, **kw):
            class R:
                def raise_for_status(self): pass
                def json(self):
                    return {"response": json.dumps({
                        "tipo": "dispensa", "salario_bruto": 2500.00,
                        "empresa": "APPS ENTREGAS SA", "descontos": [],
                        "data_documento": "2026-11-30", "observacoes": None})}
            return R()
    doc = extrair_campos("AVISO DE DISPENSA...", llm_fn=ClienteFalso())
    assert doc.tipo == "dispensa" and doc.salario_bruto == 2500.00
    print("OK  documento: extração via LLM (mock) validada")


if __name__ == "__main__":
    teste_ganho_real()
    teste_abaixo_do_minimo()
    teste_custos_personalizados()
    teste_validacao()
    teste_documento_llm_mock()
    print("\nTodos os testes do Trabalho Justo passaram.")
