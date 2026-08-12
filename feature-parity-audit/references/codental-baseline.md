# Baseline: Codental (app.codental.com.br)

Inventário de módulos da referência levantado por recon público (sem login), para orientar a exploração da Fase 2.

**Como foi obtido:** `python3 "$SKILL_DIR/scripts/mine_routes.py" https://app.codental.com.br/login`. O app é Rails server-rendered (asset pipeline, ActiveStorage, ActionCable); o bundle principal expõe as rotas usadas por JS. Reproduza o recon antes de auditar — o produto muda.

**Como usar:** rota existente é *pista*, não evidência. Cada item abaixo vira uma ou mais linhas do inventário, confirmadas na Fase 2 dentro do produto.

Toda a área autenticada redireciona para `/login`. Superfície pública: `/login`, `/registration/sign_up`, `/registration/email-exists`.

## Agenda

| Pista (rota) | Funcionalidade a confirmar |
|---|---|
| `/events.json` | Agenda como recurso próprio: visões (dia/semana), múltiplas agendas/cadeiras, arrastar e redimensionar |
| `/appointment_conflicts` | Detecção de conflito de horário no momento de marcar |
| `/suggestion_of_times/new` | Sugestão automática de horários livres |
| `/events/patients_waiting`, `patients-waiting/create`, `patients-waiting/remove` | Fila de espera / sala de espera com entrada e saída |
| `/modal_patient_returns` | Controle de retornos (recall) com lembrete de reagendamento |
| `agenda_preference`, `agenda-cookie-name` | Preferências de exibição persistidas por usuário |
| `/insights/appointments_absence` | Métrica de faltas/no-show |

Confirmar também: status da consulta (agendado, confirmado, atendido, faltou, cancelado), bloqueio de horário/agenda, recorrência, link público de autoagendamento, extensão para WhatsApp Web.

## Pacientes e prontuário

| Pista (rota) | Funcionalidade a confirmar |
|---|---|
| `/patients/`, `/patients/search.json` | Listagem com busca incremental e filtros |
| `/patients/check_existence` | Checagem de duplicidade no cadastro (CPF/nome/telefone) |
| `/patient_registrations`, `/reports/patient_registrations` | Origem/indicação do paciente e relatório de novos cadastros |
| `/patient_tags`, `/tags` | Etiquetas para segmentar pacientes |
| `/patients/evolutions/improvements` | Evolução clínica com melhoria de texto assistida por IA |
| `/patients/evolutions/transcriptions` | Transcrição de áudio para evolução |
| `/rails/active_storage/direct_uploads` | Upload de imagens/exames direto para storage |
| `/patients/generate_report` | Exportação da base de pacientes |
| `patients-overview`, `/insights/patients_overview` | Painel do paciente / visão geral |

Confirmar também: odontograma, anamnese digital enviada ao paciente, histórico de consultas, campos e validações do cadastro (CPF, responsável, convênio, endereço via CEP), foto do paciente.

## Orçamento e tratamento

| Pista (rota) | Funcionalidade a confirmar |
|---|---|
| `/quotes`, `/quotes/` | Orçamento: itens, desconto, versões, aprovação, impressão/PDF, assinatura |
| `/treatments`, `treatments-category`, `treatments-search` | Tabela de procedimentos por categoria com busca |
| `/reports/quote_analysis` | Análise de conversão de orçamentos |
| `/reports/treatment_analysis` | Tratamentos mais vendidos / por dentista |

Confirmar também: vínculo orçamento → plano de tratamento → execução do procedimento → cobrança; controle de tratamentos em andamento.

## Financeiro

| Pista (rota) | Funcionalidade a confirmar |
|---|---|
| `/financial/pending-payments` | Pendências e inadimplência por paciente |
| `/financial/bank-accounts/charges_tab` | Cobranças por conta bancária |
| `/financial/bank-accounts/statements_tab` | Extrato / lançamentos (entradas e saídas) |
| `/financial/bank-accounts/documents/status` | Onboarding de documentos da conta de recebimento |
| `/boletos/current_balance.json`, `/boleto-dashboard/transfers` | Emissão de boleto, saldo e transferências |
| `/boleto_settings/toggle-boleto-fee-interest.json` | Configuração de multa/juros no boleto |
| `/financial/commissions/commissions_fee_settings` | Comissão por dentista com regras de taxa |
| `/establishment/credit_cards` | Máquinas de cartão / formas de pagamento |
| `/establishment/dental_plans/` | Convênios e tabelas de plano odontológico |

Confirmar também: parcelamento, baixa de pagamento, caixa diário, categorias de despesa, consulta de score/pendências no Serasa antes de fechar orçamento.

## Documentos e assinatura

| Pista (rota) | Funcionalidade a confirmar |
|---|---|
| `/contract_templates.json` | Modelos de contrato |
| `/establishment/saved_custom_documents` | Documentos personalizados salvos |
| `/reports/digital_signatures` | Rastreio de assinaturas digitais |
| `/professionals/memed` | Prescrição digital via integração Memed |

Confirmar também: receituário, atestado, encaminhamento, TCLE, assinatura do paciente em tela.

## Automação e comunicação

| Pista (rota) | Funcionalidade a confirmar |
|---|---|
| `/campaigns`, `/campaigns/generate_report` | Campanhas automáticas (aniversário, retorno, inativos) com relatório |
| `/custom-campaign/create-custom-campaign` | Campanha personalizada com público e mensagem próprios |
| `/chat/conversations`, `/chat/messages/`, `/cable` | Chat interno da equipe em tempo real |
| `/nps.js` | Pesquisa de satisfação (NPS) com pacientes |

Confirmar também: confirmação automática de consulta por WhatsApp/SMS, confirmação manual, modelos de mensagem, cota de SMS.

## Relatórios e BI

`/insights` (+ `/insights/statistics`, `/insights/indication`, `/insights/patients_overview`, `/insights/appointments_absence`), `/indicators`, e relatórios com `.json` + `/export`: `appointment_analysis`, `treatment_analysis`, `quote_analysis`, `patients_without_appointments`, `patient_registrations`, `digital_signatures`. `reports-job` indica geração assíncrona de relatório grande.

Confirmar: filtros por período/dentista, exportação (CSV/XLSX), gráficos em tempo real, indicadores da home.

## Operação e configuração

| Pista (rota) | Funcionalidade a confirmar |
|---|---|
| `/inventory/autocomplete_items`, `inventory-product`, `inventory-filters` | Controle de estoque com itens e filtros |
| `/prosthetic_labs` | Cadastro e envio de trabalhos para laboratório de prótese |
| `/todos`, `/todo_lists.json`, `/todos/modal.json` | Tarefas e listas de tarefas da equipe |
| `establishment-switch`, `establishment-id` | Multi-unidade: troca de clínica na mesma conta |
| `/establishment/toggle_attribute`, `/establishment.json` | Flags de configuração da clínica |
| `/preferences/switch-theme` | Tema claro/escuro |
| `/onboarding/dismiss` | Onboarding guiado para novo usuário |
| `/establishment/subscription/*` | Autoatendimento de assinatura: cartão, status de pagamento, recobrança |
| `/cancelamento/*` | Fluxo de cancelamento com oferta de retenção, feedback e pedido de treinamento |

Confirmar também: perfis de acesso (dono, dentista, secretária) e o que cada um vê; site para a clínica; apps iOS/Android.

## Integrações declaradas

WhatsApp (confirmação de consulta e extensão para WhatsApp Web), SMS, Serasa (score e pendências por CPF), Memed (prescrição digital), emissão de boleto e transferências, maquininha de cartão, assinatura digital, apps móveis.

## Gating por plano

Três planos (Essencial, Controle, Avançado). Dimensões que variam: número de agendas, assinatura digital, emissão de boleto, campanhas automatizadas, consulta ao Serasa, pesquisa de satisfação, controle de estoque, chat interno, extensão para WhatsApp Web, cota mensal de SMS. Confirme o gating vigente em `/preco` no início da auditoria — o que estiver fora do plano contratado é `bloqueado`, nunca contornado.
