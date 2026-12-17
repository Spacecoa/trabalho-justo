# Privacidade e LGPD — Trabalho Justo

Este bot calcula ganho real e rescisão. As **contas não ficam guardadas** —
são calculadas e esquecidas. O cuidado maior é com **fotos de contracheque e
cartas de dispensa**, que podem conter dado sensível (plano de saúde,
dependentes). E atenção: se um **sindicato** operar o bot, a lista de quem usa
pode revelar **filiação sindical**, que é dado sensível — trate os registros
com esse cuidado.

## 1. Aviso de privacidade — pronto para colar no bot

> Eu sou o Trabalho Justo, um robô de informação mantido por [NOME DO
> COLETIVO]. As contas que você faz aqui não ficam guardadas. Para ler foto
> de contracheque ou carta de dispensa, eu peço sua autorização antes, e a
> foto é apagada logo depois da leitura. Responda MEUS DADOS para ver o que
> eu guardo, ou APAGAR para apagar tudo. Eu dou informação e estimativas, não
> aconselhamento jurídico. Dúvidas sobre seus dados: [E-MAIL DO COLETIVO].

## 2. Fluxo de consentimento (como funciona no código)

```
Texto com números ("ganhei 150, rodei 80 km, 12h")
        └──► calcula e responde — NADA é guardado (não precisa de autorização)

FOTO/PDF (contracheque, carta de dispensa)
        │
        ▼
Já autorizou antes? ──── NÃO ──► bot pede: "responda SIM, AUTORIZO"
        │                          (a mídia é descartada, nem é salva)
       SIM                         │
        ▼◄──────── autorização gravada no banco (só código + data)
bot lê o documento e APAGA a mídia depois
```

Sem banco de dados no ar, o bot não processa documento (*fail-closed*).

## 3. Checklist LGPD de implantação

- [ ] `AUDIT_HMAC_KEY` longa e secreta no ambiente (protege o telefone)
- [ ] Aviso de privacidade (item 1) na primeira mensagem
- [ ] E-mail do encarregado de dados divulgado
- [ ] Se sindicato opera: acesso ao banco restrito a poucas pessoas,
      para não virar lista de filiados
- [ ] HTTPS no servidor e backup criptografado
- [ ] Plano de incidente: quem avisa a ANPD e as pessoas se algo vazar
- [ ] Reforço contínuo: estimativa não é cálculo oficial — sindicato,
      contador ou advogado confirmam

## 4. ROPA — registro das operações (uma página)

| Campo | Resposta |
|---|---|
| Quem responde (controlador) | [Nome do sindicato/coletivo] |
| Contato do encarregado | [e-mail] |
| O que se coleta | Números das contas (não guardados); foto/PDF de documento (apagado após leitura); telefone (em código, nos registros) |
| Dado sensível? | Possível: saúde/dependentes no contracheque; filiação sindical indireta |
| Para quê | Calcular ganho real e estimar rescisão; explicar documentos |
| Base legal | Execução do próprio pedido (cálculos); consentimento para documentos (art. 11, I) |
| Onde fica | Servidor do coletivo; IA local, nada vai para nuvem |
| Compartilha? | Não |
| Quanto tempo | Cálculos: nenhum. Mídia: apagada após leitura. Registros: até 30 dias |
| Direitos | Comandos MEUS DADOS e APAGAR no WhatsApp |
| Incidente | [Quem avisa, prazo, canal — preencher] |
