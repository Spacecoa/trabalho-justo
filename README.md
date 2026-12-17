# Trabalho Justo

![Licença: AGPL-3.0](https://img.shields.io/badge/licen%C3%A7a-AGPL--3.0-blue)
![Python](https://img.shields.io/badge/python-3.11%2B-green)

> 🧭 **Ecossistema COLOSSO** — projeto **3** de 3
> [Core](https://github.com/Spacecoa/colosso-core) › [Leia por Mim](https://github.com/Spacecoa/leia-por-mim) › [Radar Municipal](https://github.com/Spacecoa/radar-municipal) › **Trabalho Justo**

**O que é:** um robô de WhatsApp para quem trabalha em aplicativo (motorista,
entregador) ou na informalidade. Ele faz duas contas que quase ninguém faz:

1. **Quanto você ganha de verdade por hora** — o app mostra o valor bruto;
   o robô desconta gasolina, manutenção, depreciação do veículo e o tempo
   que você fica online esperando corrida.
2. **Quanto estaria em jogo na rescisão** — aviso prévio, 13º, férias + 1/3
   e a multa de 40% do FGTS, com os artigos da lei citados. **Atenção:** essas
   verbas só existem *se a Justiça reconhecer vínculo de emprego* com o app.
   Hoje (dez/2026) não há lei que reconheça esse vínculo automaticamente —
   o PLP 12/2024 está parado na Câmara e o STF ainda não julgou o Tema 1.291.
   O robô diz isso antes de qualquer conta.

**Para quem é:** sindicatos, associações de entregadores, movimentos de
trabalhadores de app. Código aberto (AGPL-3.0).

## Como usar pelo WhatsApp (depois de instalado)

- Manda: `ganhei 150, rodei 80 km, 12 horas` → recebe a conta real
- Manda: `RESCISAO` → o robô explica primeiro a situação da lei (vínculo não
  é automático; STF ainda não decidiu) e depois pede salário, tempo de casa e
  saldo do FGTS para a estimativa condicional
- Manda foto do contracheque ou da carta de dispensa → na primeira vez ele pede
  autorização (responda **SIM, AUTORIZO**) → explicação simples
- **MEUS DADOS** mostra o que é guardado · **APAGAR** apaga tudo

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

- As contas **não ficam guardadas** — são calculadas e esquecidas; documentos
  (contracheque, dispensa) só são lidos **depois da sua autorização** e a foto
  é apagada em seguida. Comandos de privacidade: **MEUS DADOS** e **APAGAR**
  (detalhes em [docs/PRIVACIDADE.md](docs/PRIVACIDADE.md))
- Os valores de rescisão são **estimativas condicionais**: valem apenas se o
  vínculo de emprego for reconhecido em juízo (arts. 2º e 3º da CLT); sem
  vínculo, a proteção que existe hoje é o INSS como contribuinte individual ou
  MEI. O cálculo oficial exige sindicato, contador ou advogado
- O salário mínimo de referência (R$ 1.621 em 2026) está em
  `trabalho/calculadora.py` — atualize todo janeiro
- O robô sempre repete: informação, não aconselhamento jurídico

Projeto do ecossistema COLOSSO. Núcleo compartilhado: github.com/Spacecoa/colosso-core
Site do projeto: github.com/Spacecoa/colosso-site
