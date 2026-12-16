# Trabalho Justo

Assistente de direitos trabalhistas para quem vive de bico, app e informalidade —
via WhatsApp, com IA 100% open source. Eixo 3 do projeto COLOSSO.

## O que faz (v1)

1. **Calculadora de ganho real** para motoristas e entregadores de app:
   quanto você realmente ganha por hora, descontando combustível, manutenção,
   depreciação e o tempo online sem corrida.
2. **Leitor de documentos de trabalho**: foto de contracheque, notificação de
   dispensa ou contrato → explicação simples + verbas possíveis (via RAG sobre
   a CLT), com a mesma tripla verificação do Leia por Mim.
3. **Encaminhamento**: sindicato da categoria, Defensoria Pública, MPT.

## Herda do colosso-core

LLM (Ollama), WhatsApp (Evolution API), auditoria LGPD e geração de DOCX —
este repo traz apenas a lógica de domínio trabalhista.

## Rodar

```bash
pip install -r requirements.txt
python tests/test_trabalho.py
python scripts/ingerir_clt.py --offline   # baixa a CLT do Planalto (~1.835 artigos)
```

## Princípio

Informação que vira poder de negociação: quem sabe quanto ganha de verdade
e quais são seus direitos não aceita qualquer condição.
