# Trabalho Justo

**O que é:** um robô de WhatsApp para quem trabalha em aplicativo (motorista,
entregador) ou na informalidade. Ele faz duas contas que quase ninguém faz:

1. **Quanto você ganha de verdade por hora** — o app mostra o valor bruto;
   o robô desconta gasolina, manutenção, depreciação do veículo e o tempo
   que você fica online esperando corrida.
2. **Quanto a empresa te deve na rescisão** — aviso prévio, 13º, férias + 1/3
   e a multa de 40% do FGTS, com os artigos da lei citados.

**Para quem é:** sindicatos, associações de entregadores, movimentos de
trabalhadores de app. Código aberto (AGPL-3.0).

## Como usar pelo WhatsApp (depois de instalado)

- Manda: `ganhei 150, rodei 80 km, 12 horas` → recebe a conta real
- Manda: `RESCISAO` → o robô pede salário, tempo de casa e saldo do FGTS
- Manda foto do contracheque ou da carta de dispensa → explicação simples

## Como colocar para funcionar

```bash
git clone https://github.com/Spacecoa/trabalho-justo.git
cd trabalho-justo
pip install -r requirements.txt

# Testar (não precisa de nada rodando)
python tests/test_trabalho.py
python tests/test_completo.py

# Baixar a CLT oficial (base das respostas jurídicas)
python scripts/ingerir_clt.py --offline
```

Para o WhatsApp, usa a mesma Evolution API do irmão mais velho
(github.com/Spacecoa/leia-por-mim) — instância "trabalho-justo".

## Limites honestos

- Os valores de rescisão são **estimativas** para a pessoa saber o que esperar;
  o cálculo oficial exige sindicato, contador ou advogado
- O salário mínimo de referência (R$ 1.621 em 2026) está em
  `trabalho/calculadora.py` — atualize todo janeiro
- O robô sempre repete: informação, não aconselhamento jurídico

Projeto do ecossistema COLOSSO. Núcleo compartilhado: github.com/Spacecoa/colosso-core
