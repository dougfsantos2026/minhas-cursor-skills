---
name: feature-parity-audit
description: >-
  Audita as funcionalidades de um SaaS de referência navegando pelo produto com o
  Playwright MCP (preset pronto para o Codental, app.codental.com.br), repete os
  mesmos fluxos no app do usuário (localhost ou staging) e gera um relatório de
  gaps com backlog priorizado. Use quando o usuário pedir comparação de
  funcionalidades com um concorrente, paridade de features, "o que falta no meu
  site/sistema", auditoria de funcionalidades, feature gap analysis, benchmarking
  de produto ou testes exploratórios de fluxos (agendamento, cadastro, orçamento,
  financeiro) com Playwright.
---

# Feature Parity Audit

Auditoria de paridade de funcionalidades entre um **produto de referência** (concorrente) e o **app do usuário**, executada com o Playwright MCP em navegador real.

O resultado não é um relatório de bugs: é um **inventário de funcionalidades comparado** e um **backlog priorizado** do que falta implementar.

Preset incluído: Codental (software odontológico). O mesmo processo serve para qualquer par referência/app — troque o baseline.

## Pré-requisitos

1. **Playwright MCP configurado** no cliente. Config recomendada para esta skill (`~/.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "playwright": {
      "command": "npx",
      "args": [
        "-y", "@playwright/mcp@latest",
        "--caps=testing,storage",
        "--viewport-size=1440x900",
        "--output-dir=./audit/artifacts"
      ]
    }
  }
}
```

`--caps=testing` habilita `browser_verify_*`; `--caps=storage` habilita `browser_storage_state` (reaproveitar login entre sessões). Modo headed (padrão) é preferível: fluxos com reCAPTCHA, OTP e confirmação por WhatsApp exigem intervenção humana.

2. **Acesso legítimo à referência**: conta própria do usuário (trial ou assinatura). No Codental o cadastro é aberto em `https://app.codental.com.br/registration/sign_up`.
3. **App do usuário rodando** e acessível (ex.: `http://localhost:3000`), de preferência com dados de teste.

Se o Playwright MCP não estiver disponível no ambiente, pare e informe: as fases 2 e 3 não podem ser simuladas com `curl`. A fase 1 (recon) funciona sem ele.

## Regras invioláveis

- **Conta própria, sempre.** Nunca usar credenciais de terceiros, nunca tentar burlar login, paywall ou gating de plano. Funcionalidade indisponível no plano contratado é registrada como `bloqueado`, não investigada por outros meios.
- **Zero dado real de paciente.** O tenant da referência precisa ser trial/demo com dados sintéticos. Se aparecer qualquer dado pessoal real, não capture screenshot, não copie para o relatório (LGPD).
- **Só leitura no que for de terceiro.** Criar registros apenas no tenant de teste do usuário. Nunca excluir/alterar dados que não foram criados na própria auditoria.
- **Ritmo humano.** Uma sessão de navegador por vez, sem paralelizar requisições contra a referência. Se aparecer bloqueio, rate limit ou captcha, pare e pergunte ao usuário.
- **Comparar funcionalidade, não copiar produto.** Registre *o que* o produto faz e *quais campos/estados* existem. Nunca copie código, HTML, CSS, textos de marketing ou assets.

## Fase 0 — Briefing (obrigatória)

Antes de abrir o navegador, feche o escopo com o usuário. Use `AskUserQuestion` (uma pergunta por bloco) e não presuma respostas:

| # | Pergunta | Por que importa |
|---|---|---|
| 1 | Tem conta própria na referência? Qual plano? | Features são gated por plano; sem login a auditoria fica limitada à superfície pública |
| 2 | URL/porta do seu app + credenciais de teste e perfis (dono, dentista, secretária) | Define alvo e cobertura de permissões |
| 3 | Quais módulos priorizar? (agenda, pacientes/prontuário, orçamento, financeiro, documentos, relatórios, automações, extras) | Auditoria completa é longa; priorizar dá resultado útil mais rápido |
| 4 | Pode **criar registros** (paciente/consulta/orçamento) nos dois lados ou só observar? | Define profundidade: passiva vs fluxo executado ponta a ponta |
| 5 | Precisa cobrir mobile/responsivo e o app nativo? | Muda viewport e escopo |
| 6 | Onde gravar a saída? (padrão: `audit/` na raiz do projeto) | Evita poluir o repo errado |
| 7 | Formato final: relatório markdown, CSV do backlog, issues no GitHub? | Define entrega |

Confirme por escrito o entendimento (referência, escopo, profundidade, saída) antes de seguir.

## Checklist de progresso

Copie e mantenha atualizado com o TODO tool:

```
- [ ] Fase 0: briefing fechado
- [ ] Fase 1: recon sem login (referência + app do usuário)
- [ ] Fase 2: exploração da referência (fluxos priorizados)
- [ ] Fase 3: mesmos fluxos no app do usuário
- [ ] Fase 4: inventário classificado (inventario.csv)
- [ ] Fase 5: relatório + backlog priorizado
```

## Fase 1 — Recon sem login

Levanta o mapa de módulos antes de gastar interação de navegador. Rode nos **dois** lados:

```bash
python scripts/mine_routes.py https://app.codental.com.br/login --out audit/recon-referencia.md
python scripts/mine_routes.py http://localhost:3000 --out audit/recon-meu-app.md
```

O script baixa o HTML com user-agent de navegador, coleta os bundles JS/CSS e extrai strings de rota, agrupando por módulo. Rode `--help` antes de customizar.

Complementos:
- Ler `references/codental-baseline.md` — inventário de módulos da referência já levantado, com o mapeamento rota → funcionalidade e o gating por plano.
- Páginas públicas de produto/preço da referência para o gating de plano (no Codental: `/preco`, `/sistema-para-dentista`).
- No app do usuário: rotas do próprio código (router, controllers, migrations) valem mais que o bundle. Use Grep/Glob.

Saída da fase: lista de módulos candidatos dos dois lados. Rota existir não é evidência de funcionalidade pronta — só define o que investigar na Fase 2.

## Fase 2 — Explorar a referência

Leia `references/playwright-mcp.md` (mapa de ações → tools, padrão snapshot-first, persistência de sessão) e `references/fluxos-canonicos.md` (os fluxos e os pontos de comparação de cada um).

Loop por fluxo priorizado:

1. **Login uma vez.** Autentique com as credenciais do usuário e salve a sessão (`browser_storage_state`) para não relogar a cada fluxo.
2. **Percorra o fluxo real**, do começo ao fim, como um usuário: `browser_navigate` → `browser_snapshot`/`browser_find` → `browser_click`/`browser_fill_form` → verificar.
3. **Registre a estrutura, não só o resultado**: campos do formulário (nome, tipo, obrigatoriedade, máscara, validação), status possíveis de um registro, filtros de listagem, ações em massa, opções de exportação, gatilhos de automação, permissões.
4. **Capture evidência**: `browser_take_screenshot` por etapa relevante, nome `ref-<fluxo>-<etapa>.png`. Anote o caminho no inventário.
5. **Anote o inesperado**: atalhos, integrações (WhatsApp, Serasa, Memed, boleto), campos com IA, automações agendadas. É aí que costumam estar os gaps que o usuário não imaginava.
6. Se um fluxo estiver indisponível no plano, marque `bloqueado` e siga. Não insista.

Alimente `audit/inventario.csv` (schema em `assets/inventario-template.csv`) enquanto explora, uma linha por funcionalidade granular — não uma linha por módulo. Granularidade correta: "agenda: sugestão automática de horário livre", não "agenda".

## Fase 3 — Repetir no app do usuário

Mesmos fluxos, mesma ordem, mesmos pontos de comparação. Sem improvisar critérios novos: a régua é o inventário da Fase 2.

Para cada linha do inventário, atribua `meu_status`:

| Status | Critério |
|---|---|
| `ok` | Existe e cobre o mesmo caso de uso ponta a ponta |
| `parcial` | Existe mas incompleto (falta campo, automação, filtro, exportação, validação) — descreva o que falta em `observacao` |
| `ausente` | Não existe |
| `bloqueado` | Não foi possível verificar (permissão, plano, ambiente) — diga o motivo |
| `na` | Não se aplica ao produto do usuário (decisão de escopo, não gap) |

Evidência é obrigatória para `ok` e `parcial`: screenshot ou trecho de snapshot que comprove. Sem evidência, o status é `bloqueado`.

Erros de console (`browser_console_messages`) e requisições falhando (`browser_network_requests`) no app do usuário entram numa seção separada do relatório: são bugs encontrados de passagem, não gaps de funcionalidade.

## Fase 4 — Classificar e gerar o relatório

Preencha `prioridade` de cada linha:

- `P0` — bloqueia a operação básica da clínica (agendar, cadastrar paciente, registrar recebimento).
- `P1` — diferencial competitivo forte, citado no marketing da referência e usado no dia a dia (confirmação automática, orçamento com aprovação, odontograma).
- `P2` — conveniência, ganho de tempo, relatórios avançados.
- `P3` — nicho, cosmético ou dependente de integração paga.

Gere o relatório:

```bash
python scripts/build_gap_report.py audit/inventario.csv -o audit/relatorio-paridade.md
```

O script calcula a paridade por módulo e monta o backlog ordenado por prioridade (`ok`=1, `parcial`=0,5, `ausente`=0; `na`/`bloqueado` ficam fora do denominador e são listados à parte). Não faça essas contas na mão.

## Fase 5 — Backlog e fechamento

No relatório final, para cada gap `P0`/`P1` escreva uma linha acionável: **o que implementar**, **onde entra no app do usuário** (rota/tela existente), **dependência** (integração externa, modelo de dados novo, job agendado). Sem estimativa de prazo.

Feche o resumo com: paridade geral e por módulo, os 5 gaps de maior impacto, o que não foi verificado (e por quê) e o que a referência **não** tem que o app do usuário tem (vantagem a preservar).

Template em `assets/relatorio-template.md`.

## Retomada

Auditoria costuma passar de uma sessão. Ao ser invocada de novo, antes de qualquer coisa: leia `audit/inventario.csv`, identifique o último fluxo com linhas preenchidas, informe ao usuário onde parou e retome do fluxo seguinte. Nunca recomece do zero sem confirmar.

## Arquivos de apoio

- `references/codental-baseline.md` — inventário de módulos da Codental (rota → funcionalidade), gating por plano e integrações conhecidas.
- `references/fluxos-canonicos.md` — os 12 fluxos da auditoria com passos e pontos de comparação.
- `references/playwright-mcp.md` — mapa ação → tool, snapshot-first, sessão persistida, dados sintéticos, obstáculos comuns.
- `scripts/mine_routes.py` — recon do mapa de rotas sem login.
- `scripts/build_gap_report.py` — relatório e backlog a partir do inventário.
- `assets/inventario-template.csv` — schema do inventário.
- `assets/relatorio-template.md` — estrutura do relatório final.
