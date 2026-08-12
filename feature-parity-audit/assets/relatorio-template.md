# Estrutura do relatório final

`scripts/build_gap_report.py` gera as seções calculadas (resumo, paridade por módulo, backlog, vantagens, não verificado). Este template é para o que o script **não** consegue escrever: contexto, leitura estratégica e plano de ação.

Monte o entregável nesta ordem, colando as seções geradas onde indicado.

---

## 1. Contexto da auditoria

- Referência auditada, plano contratado e data.
- App auditado: URL, versão/commit, ambiente, perfis de acesso usados.
- Escopo acordado na Fase 0: fluxos auditados e fluxos deixados de fora.
- Profundidade: só observação ou criação de registros.
- Limitações conhecidas (plano, captcha, integração paga, ambiente sem dados).

## 2. Veredito em cinco linhas

Uma leitura direta, sem tabela: onde o app está em paridade, onde está atrás, e o que precisa sair primeiro. Escreva para alguém que só vai ler esta seção.

## 3. Números

_(colar do relatório gerado: resumo por status + paridade por módulo)_

## 4. Os cinco gaps de maior impacto

Para cada um, quatro linhas:

```
### <Funcionalidade>
- O que a referência faz: <comportamento observado, com campos/estados>
- Situação no meu app: <ausente | parcial e o que falta>
- Onde entra: <rota/tela existente que recebe a mudança>
- Dependência: <modelo de dados novo, job agendado, integração externa, nenhuma>
```

Sem estimativa de prazo. Se a dependência for integração paga, diga qual e o que ela substitui.

## 5. Backlog completo

_(colar do relatório gerado: backlog priorizado)_

## 6. Vantagens a preservar

_(colar do relatório gerado + comentário sobre o que vale destacar comercialmente)_

## 7. Não verificado

_(colar do relatório gerado + o que seria necessário para verificar: outro plano, outro perfil, dados de teste)_

## 8. Bugs encontrados de passagem

Erros de console, requisições 4xx/5xx, validações furadas e perda de dados observados no app auditado. Não são gaps de paridade; entram como lista separada com passos de reprodução.

## 9. Rastro da auditoria

- Inventário: `audit/inventario.csv`
- Recon: `audit/recon-referencia.md`, `audit/recon-meu-app.md`
- Evidências: `audit/artifacts/`
- Registros de teste criados (para limpeza), por lado.
