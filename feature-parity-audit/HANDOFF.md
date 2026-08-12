# Handoff para o Claude Code

Passagem de bastão da auditoria de paridade **Codental × app do usuário**. Este arquivo é autocontido: quem ler daqui consegue continuar sem o histórico da conversa anterior.

## Estado atual

| Item | Situação |
|---|---|
| Skill `feature-parity-audit` | **Pronta.** Briefing do usuário já embutido no `SKILL.md` |
| Recon da referência | **Feito** sem login: 89 rotas em 40 módulos, mapeadas em `references/codental-baseline.md` |
| Recon do app do usuário | **Não feito** — depende da URL/porta |
| Exploração com navegador (Fases 2 e 3) | **Não iniciada.** Nenhuma tela foi aberta, nenhum registro criado |
| `audit/inventario.csv` | **Não existe ainda.** Será criado na Fatia 1 a partir de `assets/inventario-template.csv` |

Nada foi executado em navegador porque o ambiente anterior (cloud agent) não tinha Playwright MCP. Todo o trabalho de navegação começa agora, na máquina do usuário.

## Instalação

**1. Skill.** Instale como skill pessoal, sem precisar clonar o repositório de skills nem sujar o repo do app:

```bash
mkdir -p ~/.claude/skills
curl -sL "https://github.com/dougfsantos2026/minhas-cursor-skills/archive/refs/heads/main.tar.gz" -o /tmp/skills.tar.gz
tar -xzf /tmp/skills.tar.gz -C /tmp
cp -r /tmp/minhas-cursor-skills-main/feature-parity-audit ~/.claude/skills/
```

Se já tiver o repositório de skills clonado, `cp -r feature-parity-audit ~/.claude/skills/` resolve. Para versionar junto com o app, use `<projeto>/.claude/skills/` em vez do caminho pessoal.

Enquanto a skill não estiver na `main` do repositório de skills, troque no comando acima `heads/main.tar.gz` por `heads/cursor/skill-auditoria-paridade-funcionalidades-ade6.tar.gz` e o diretório extraído por `/tmp/minhas-cursor-skills-cursor-skill-auditoria-paridade-funcionalidades-ade6`.

O nome do diretório define o comando: `/feature-parity-audit`.

**Caminho dos scripts.** A sessão roda no projeto do app, os scripts moram na skill. Defina uma vez por sessão de terminal:

```bash
SKILL_DIR=~/.claude/skills/feature-parity-audit
```

Saídas continuam relativas ao projeto (`audit/...`).

**2. Playwright MCP.** Registre no escopo do projeto do app:

```bash
claude mcp add playwright -- npx -y @playwright/mcp@latest \
  --caps=testing,storage --viewport-size=1440x900 --output-dir=./audit/artifacts
```

Confirme com `claude mcp list` (ou `/mcp` dentro da sessão) antes de começar. `--caps=testing` habilita as tools `browser_verify_*`; `--caps=storage` habilita `browser_storage_state`, usada para reaproveitar login entre sessões e alternar entre perfis de acesso. Modo headed (padrão) é intencional: reCAPTCHA e código por e-mail exigem a pessoa na frente da tela.

**3. Comece a sessão dentro do projeto do app do usuário**, não dentro do repositório de skills. A saída (`audit/`) pertence ao projeto do app.

## Contexto em um parágrafo

O usuário tem um sistema de gestão odontológica próprio e quer saber o que falta nele comparado ao Codental (`app.codental.com.br`), um SaaS concorrente maduro. A auditoria percorre o Codental com navegador real, registra cada funcionalidade em nível granular, repete os mesmos fluxos no app dele e produz um backlog priorizado. O entregável não é relatório de bugs: é inventário comparado + backlog.

## Decisões já fechadas (não repergunte)

| Item | Decisão |
|---|---|
| Acesso à referência | Trial de 7 dias, acesso aparentemente total. **Sem pressa** — o usuário retoma o acesso quando precisar e a auditoria é retomável |
| Ritmo | **Incremental, em 6 fatias.** Cada fatia: referência → app do usuário → relatório parcial → **espera o aval dele** antes da próxima |
| Profundidade | **Criar registros** ponta a ponta nos dois lados, com dados sintéticos prefixados `Teste QA` |
| Mensageria | **Proibido disparar mensagem** (WhatsApp, SMS, e-mail). Automação é auditada por inspeção de configuração |
| Perfis | O usuário tem todos os perfis mas **não definiu o padrão de permissão**. A matriz de permissões da referência é entregável (`audit/matriz-permissoes.md`) |
| Mobile | Incluir, mas como **passe final** (Fatia 6), em viewport 393x852 |
| Saída | `audit/` na raiz do projeto do app: versiona inventário, relatórios, matriz e recon; ignora screenshots, snapshots e arquivos de sessão |

## O que perguntar antes de começar

Só duas coisas:

1. **URL e porta do app** (ex.: `http://localhost:3000`) e confirmação de que está rodando.
2. **Credenciais de teste por perfil** — dono, dentista, secretária (a Fatia 5 compara as três visões).

Credenciais do Codental o usuário fornece na hora de logar na referência. Nada disso vai para arquivo, relatório, screenshot ou commit.

## Guardrails (não negociáveis)

- **Nenhuma mensagem é disparada.** Chegou na tela com botão de enviar? Registre modelo, variáveis, gatilho e destinatário, e **pare ali**. Se a única forma de verificar for disparando, marque `bloqueado` com motivo "exige disparo real".
- **Conta própria, sempre.** Nunca burlar login, paywall ou gating de plano. Fora do plano contratado é `bloqueado`, não investigado por outro caminho.
- **Zero dado real de paciente.** Tenant de teste com dados sintéticos. Se aparecer dado pessoal real na tela, não capture screenshot e não copie para o relatório (LGPD).
- **Nada destrutivo** em dado que não foi criado pela própria auditoria.
- **Ritmo humano**, uma sessão de navegador por vez, sem paralelizar contra a referência.
- **Comparar funcionalidade, não copiar produto.** Registrar o que o produto faz e quais campos/estados existem. Nunca copiar código, HTML, CSS, texto de marketing ou asset.

## Ordem de execução

| Fatia | Fluxos | Depende de |
|---|---|---|
| 1 | F2 pacientes, F3 agenda | — |
| 2 | F7 prontuário/odontograma, F8 orçamento | paciente criado na Fatia 1 |
| 3 | F9 financeiro | orçamento aprovado na Fatia 2 |
| 4 | F4 automação (só configuração), F11 relatórios | dados criados nas fatias anteriores |
| 5 | F1, F5, F6, F10, F12 + matriz de permissões | — |
| 6 | Passe mobile nos fluxos das Fatias 1 e 2 | — |

Antes da Fatia 1, rode o recon do app do usuário:

```bash
python3 "$SKILL_DIR/scripts/mine_routes.py" http://localhost:3000 --out audit/recon-meu-app.md
```

No app do usuário, as rotas do próprio código (router, controllers, migrations) valem mais que o bundle — use busca no código junto com o recon.

Relatório parcial ao fim de cada fatia:

```bash
python3 "$SKILL_DIR/scripts/build_gap_report.py" audit/inventario.csv --fluxo F2,F3 -o audit/relatorio-fatia1.md
```

## O que ler e quando

| Arquivo | Quando |
|---|---|
| `SKILL.md` | Sempre, primeiro. Fases, fatias, guardrails, statuses do inventário |
| `references/codental-baseline.md` | Antes da Fatia 1. Diz o que procurar em cada módulo da referência |
| `references/fluxos-canonicos.md` | No início de cada fatia. Passos e pontos de comparação dos fluxos daquela fatia |
| `references/playwright-mcp.md` | Antes da primeira interação de navegador. Mapa ação → tool, snapshot-first, sessão por perfil |
| `assets/inventario-template.csv` | Ao criar `audit/inventario.csv`. É o schema, com exemplos preenchidos |
| `assets/relatorio-template.md` | No fechamento, para montar o entregável final |
| `references/briefing.md` | Só se o usuário quiser auditar outra referência que não o Codental |

## Armadilhas conhecidas

- **`app.codental.com.br` com user-agent não reconhecido cai em `/update-browser`.** O Playwright MCP usa Chrome real, então não afeta a navegação; afeta só `curl`. O `mine_routes.py` já manda user-agent de Chrome.
- **Toda a área autenticada redireciona para `/login`.** Recon sem login só alcança `/login` e `/registration/sign_up` — por isso o baseline foi extraído do bundle JS.
- **`ref` de elemento é efêmero.** Depois de qualquer ação que re-renderize a tela, pegue o ref de novo. Use `browser_find` em vez de `browser_snapshot` completo para economizar contexto.
- **Granularidade do inventário** é o erro mais fácil de cometer: uma linha por capacidade verificável ("agenda detecta conflito de horário ao salvar"), nunca uma linha por módulo ("agenda").
- **Evidência é obrigatória** para status `ok` e `parcial`. Sem screenshot ou trecho de snapshot, o status é `bloqueado`.

## Hipóteses a confirmar (não são conclusões)

Do recon do bundle, três candidatos a gap `P0`/`P1` que sistemas próprios costumam não ter no começo — todos precisam de confirmação no navegador, nos dois lados:

1. Detecção de conflito de horário ao salvar consulta (`/appointment_conflicts` na referência).
2. Aviso de duplicidade de paciente antes de salvar (`/patients/check_existence`).
3. Status de atendimento com histórico de mudança (agendado → confirmado → chegou → atendido → faltou).

Outros achados do bundle que o usuário provavelmente não imagina que existem: sugestão automática de horários livres, fila de espera, controle de retornos (recall), evolução clínica com melhoria de texto por IA e transcrição de áudio, comissão por dentista com regra de taxa, campanhas automáticas segmentadas e consulta de score do paciente no Serasa antes de fechar orçamento.

## Prompt inicial sugerido

```
Use a skill feature-parity-audit para auditar o Codental (app.codental.com.br)
contra o meu app. Leia HANDOFF.md primeiro: o briefing já está fechado, não
precisa reperguntar o escopo.

Meu app: <URL:porta>
Credenciais de teste: <perfil/usuário/senha por perfil>

Comece pelo recon do meu app e depois a Fatia 1 (F2 pacientes + F3 agenda).
Pare no fim da fatia com o relatório parcial e espere meu ok antes da Fatia 2.
Não dispare nenhuma mensagem em nenhum dos dois lados.
```
