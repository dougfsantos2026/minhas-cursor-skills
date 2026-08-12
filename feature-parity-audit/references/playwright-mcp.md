# Playwright MCP na auditoria de paridade

Guia operacional: quais tools usar, em que ordem, e como não estourar o contexto nem quebrar as regras da Fase 0.

## Padrão obrigatório: snapshot-first

O Playwright MCP age sobre `ref` de elementos vindos do snapshot de acessibilidade. Nunca chute um seletor.

```
1. browser_navigate { url }
2. browser_find { text: "Novo paciente" }     ← localiza e devolve o ref com contexto
3. browser_click { element: "botão Novo paciente", target: "<ref>" }
4. verificação (browser_verify_text_visible / browser_find / browser_snapshot)
```

`ref` é efêmero: depois de qualquer ação que re-renderize a tela, obtenha o ref de novo. Não reaproveite ref de snapshot anterior.

**Economia de contexto** (auditoria tem muitas telas):
- `browser_find { text | regex }` em vez de `browser_snapshot` completo, quando você só precisa achar um elemento.
- `browser_snapshot { depth: 3 }` para entender a estrutura da tela sem despejar a árvore inteira.
- `browser_snapshot { filename: "audit/snapshots/ref-f3-agenda.md" }` grava em arquivo em vez de devolver no contexto — use para telas grandes que você vai citar como evidência.

## Mapa ação → tool

| Ação | Tool e parâmetros |
|---|---|
| Abrir URL | `browser_navigate { url }` |
| Voltar | `browser_navigate_back {}` |
| Ler a tela | `browser_snapshot { target?, filename?, depth?, boxes? }` |
| Achar elemento/texto | `browser_find { text }` ou `{ regex }` |
| Clicar | `browser_click { element?, target, doubleClick?, button?, modifiers? }` |
| Digitar | `browser_type { element?, target, text, submit?, slowly? }` |
| Formulário inteiro | `browser_fill_form { fields }` |
| Select | `browser_select_option { element?, target, values }` |
| Tecla | `browser_press_key { key }` |
| Hover | `browser_hover { element?, target }` |
| Arrastar (remarcar consulta) | `browser_drag { startElement?, startTarget, endElement?, endTarget }` |
| Esperar | `browser_wait_for { time? , text?, textGone? }` |
| Upload | `browser_file_upload { paths }` (caminhos absolutos) |
| Diálogo nativo | `browser_handle_dialog { accept, promptText? }` |
| Abas / sessão anônima | `browser_tabs { action, index?, url? }` |
| Viewport | `browser_resize { width, height }` |
| Screenshot | `browser_take_screenshot { filename, element?, target?, fullPage?, scale? }` |
| Erros de JS | `browser_console_messages { level: "error", filename? }` |
| Requisições | `browser_network_requests { static: false, filter?, filename? }` |
| Assertiva de texto | `browser_verify_text_visible { text }` |
| Assertiva de elemento | `browser_verify_element_visible { role, accessibleName }` |
| Assertiva de valor | `browser_verify_value { ... }` |
| Salvar login | `browser_storage_state { filename }` |
| Restaurar login | `browser_set_storage_state { filename }` |
| JS na página | `browser_evaluate { function, target?, filename? }` |

`browser_verify_*` exige `--caps=testing`; as tools de storage/cookie exigem `--caps=storage`. Antes de usar `browser_fill_form`, confira o schema de `fields` na listagem de tools do servidor.

Nunca use `browser_run_code_unsafe`, `browser_route` ou manipulação de cookies para forçar acesso a área não liberada pelo plano ou pelo perfil.

## Sessão: logar uma vez por lado

```
1. browser_navigate { url: "<referência>/login" }
2. preencher credenciais (fornecidas pelo usuário) e submeter
3. browser_verify_text_visible { text: "<algo do painel logado>" }
4. browser_storage_state { filename: "audit/session-referencia.json" }
```

Nas sessões seguintes: `browser_set_storage_state { filename: "audit/session-referencia.json" }` e depois `browser_navigate`. Se cair no login, a sessão expirou — refaça o passo 2.

Um arquivo de sessão por lado (`session-referencia.json`, `session-meu-app.json`) e por perfil de acesso (`session-referencia-secretaria.json`, `session-meu-app-dentista.json`). Na auditoria de permissões (F12), alternar entre perfis é só `browser_set_storage_state` + `browser_navigate` — bem mais barato que relogar, e permite comparar a mesma tela vista por perfis diferentes.

Arquivos de sessão contêm cookie de autenticação: ficam em `audit/` **ignorado pelo git**, nunca commitados.

Credenciais ficam só na conversa e nos arquivos de sessão. **Nunca** escreva usuário, senha ou token no inventário, no relatório, em screenshot ou em commit. Adicione `audit/` ao `.gitignore` do projeto do usuário se ele não quiser versionar evidências.

## Fluxos que envolvem terceiros

| Obstáculo | Como lidar |
|---|---|
| Botão de enviar mensagem (WhatsApp, SMS, e-mail) | **Não clicar.** Registrar modelo, variáveis, gatilho e destinatário a partir da tela, e sair |
| reCAPTCHA no cadastro | Modo headed, pedir ao usuário para resolver, só então continuar. Nunca tentar contornar |
| Código por e-mail/SMS/OTP | Pedir o código ao usuário; não acessar caixa de e-mail de terceiros |
| Pagamento real (boleto, cartão) | Ir até a tela final e **parar**. Registrar os campos e opções, não concluir a cobrança |
| Integração paga (Serasa, Memed) | Registrar existência e ponto de entrada. Não consumir crédito sem autorização explícita |
| Ação destrutiva (excluir paciente/registro) | Só em registro criado pela própria auditoria, e apenas quando "excluir" for o ponto de comparação |

Antes de clicar em qualquer botão cujo rótulo contenha "enviar", "disparar", "confirmar envio", "notificar" ou "WhatsApp", pare e confirme que a ação não sai do sistema. Na dúvida, não clique: registre o que a tela oferece.

## Dados sintéticos

Convenção completa em `references/fluxos-canonicos.md`. Resumo: `Teste QA <ddmm>`, CPF válido pelo dígito verificador mas de ninguém, telefone `(11) 90000-0001`, e-mail em `@example.com` (domínio reservado, não entrega a ninguém). Nunca contato real — nenhuma mensagem é disparada nesta auditoria, e o contato inválido é a segunda camada de proteção.

No fim de cada fatia, liste os registros criados em cada lado para o usuário poder limpar.

## Evidência

- Screenshot por etapa relevante: `audit/artifacts/ref-f3-01-agenda-conflito.png` e `meu-f3-01-agenda-conflito.png` — mesmo sufixo nos dois lados facilita o diff visual.
- `fullPage: true` para telas de listagem e relatório.
- Snapshot em arquivo quando a evidência é a *estrutura* (campos de um formulário, colunas de uma tabela).
- Antes de capturar, confirme que não há dado pessoal real na tela.

## Sinais que valem gap, mas não são funcionalidade

Colete durante a Fase 3 e reporte à parte:
- `browser_console_messages { level: "error" }` ao fim de cada fluxo no app do usuário.
- `browser_network_requests { static: false }` para requisição 4xx/5xx e chamada lenta.
- Campo que aceita valor inválido, formulário que perde dados ao voltar, ação sem feedback visual.

Isso entra na seção "Bugs encontrados de passagem" do relatório, nunca misturado ao backlog de paridade.
