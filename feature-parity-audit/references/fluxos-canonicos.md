# Fluxos canônicos da auditoria

Doze fluxos, na ordem em que devem ser auditados (cada um depende dos anteriores). Execute o mesmo fluxo na referência (Fase 2) e no app do usuário (Fase 3), com os mesmos pontos de comparação.

Cada **ponto de comparação** vira uma linha do inventário. Escreva-os como capacidade verificável ("agenda detecta conflito de horário ao salvar"), nunca como nome de módulo ("agenda").

Convenção de dados sintéticos: paciente `Teste QA <timestamp>`, telefone próprio do usuário (fluxos disparam WhatsApp/SMS de verdade), e-mail descartável do usuário, CPF de teste válido pelo dígito verificador. Nunca dado de pessoa real.

---

## F1 — Cadastro e onboarding da clínica

**Passos:** abrir a URL de cadastro → preencher dados da clínica/profissional → confirmar e-mail → primeiro acesso → wizard/onboarding.

**Pontos de comparação:** campos exigidos no cadastro; validação de e-mail já existente sem submeter o formulário; verificação de e-mail/telefone; trial sem cartão; wizard de configuração inicial (horário de atendimento, procedimentos, usuários); checklist/tour de primeiro uso; import de base de pacientes.

**Cuidado:** reCAPTCHA no cadastro exige modo headed e ação humana. Combine com o usuário antes.

---

## F2 — Cadastro de paciente

**Passos:** novo paciente → preencher dados mínimos → salvar → reabrir para conferir persistência → tentar cadastrar duplicata.

**Pontos de comparação:** campos disponíveis (dados pessoais, CPF, RG, data de nascimento, responsável legal para menores, endereço com preenchimento por CEP, convênio, origem/indicação, observações, foto); campos obrigatórios; máscaras e validação (CPF válido, telefone, e-mail); aviso de duplicidade antes de salvar; etiquetas/tags; anexos; busca incremental na listagem; filtros e ordenação da listagem; exportação da base; consulta de score/pendências financeiras do CPF.

---

## F3 — Agendamento

**Passos:** abrir agenda → escolher horário livre → marcar consulta para o paciente do F2 → mudar status → mover para outro horário → tentar marcar dois na mesma cadeira/horário → cancelar.

**Pontos de comparação:** visões (dia, semana, mês, por profissional/cadeira); múltiplas agendas simultâneas; criar consulta pelo clique no slot; duração e procedimento na marcação; arrastar para remarcar e redimensionar duração; detecção de conflito; sugestão de horários livres; bloqueio de horário/férias/almoço; recorrência; consulta de encaixe; status do atendimento (agendado, confirmado, chegou, em atendimento, atendido, faltou, cancelado) e histórico de mudança; fila/sala de espera; controle de retornos (recall); horas livres visíveis entre consultas; impressão/exportação da agenda do dia.

---

## F4 — Confirmação, lembrete e automação

**Passos:** disparar confirmação manual da consulta do F3 → conferir a mensagem recebida → inspecionar as automações configuráveis.

**Pontos de comparação:** confirmação manual por WhatsApp/SMS; confirmação automática agendada (quantas horas antes, quantas tentativas); resposta do paciente atualizando o status na agenda; modelos de mensagem editáveis com variáveis; campanhas automáticas (aniversário, retorno semestral, paciente inativo, orçamento não fechado); campanha personalizada com público segmentado; relatório de envios e taxa de resposta; cota/custo de envio; registro do histórico de mensagens no paciente.

---

## F5 — Autoagendamento pelo paciente

**Passos:** obter o link público de agendamento → abrir em sessão anônima (`browser_tabs` nova aba, sem sessão) → agendar → conferir a consulta na agenda interna.

**Pontos de comparação:** existência do link/página pública; escolha de profissional, procedimento e horário; horários ofertados respeitando a agenda real e os bloqueios; identificação do paciente (novo vs existente); confirmação por e-mail/WhatsApp; a consulta cai na agenda com status próprio ("aguardando aprovação"); personalização visual da página.

---

## F6 — Anamnese digital

**Passos:** enviar a anamnese ao paciente → abrir o link como paciente → responder → conferir o resultado no prontuário.

**Pontos de comparação:** envio por link/WhatsApp para o paciente responder sozinho; formulário editável pela clínica (perguntas próprias, tipos de resposta); condicionais entre perguntas; alertas automáticos (alergia, diabetes, anticoagulante) destacados no prontuário; versionamento e reenvio periódico; assinatura do paciente; anamnese respondida em tela pela secretária.

---

## F7 — Prontuário, odontograma e evolução

**Passos:** abrir o prontuário do paciente → marcar um dente/procedimento no odontograma → lançar evolução → anexar imagem → assinar.

**Pontos de comparação:** odontograma (permanente e decíduo, faces do dente, condições e procedimentos, histórico visual); plano de tratamento por dente; evolução clínica com data/autor e travamento após assinatura; assistência de IA na escrita da evolução; transcrição de áudio para texto; anexos (imagens, exames, PDFs) com limite de armazenamento; visualizador/comparador de imagens; periograma; histórico completo de consultas e pagamentos na mesma tela; impressão do prontuário; trilha de auditoria de quem alterou o quê.

---

## F8 — Orçamento e plano de tratamento

**Passos:** criar orçamento para o paciente → adicionar procedimentos → aplicar desconto → apresentar/enviar → aprovar → gerar plano de tratamento → executar um procedimento → conferir o reflexo no financeiro.

**Pontos de comparação:** tabela de procedimentos própria com preço por convênio; busca de procedimento por nome/código; itens vinculados a dente/face; desconto por item e total; múltiplas versões/alternativas do orçamento; PDF e envio ao paciente; aprovação com assinatura digital; conversão automática em plano de tratamento; execução de procedimento dando baixa no plano e gerando cobrança; controle de tratamentos em andamento e não iniciados; relatório de conversão de orçamentos; comissão do dentista calculada na execução.

---

## F9 — Financeiro

**Passos:** registrar recebimento do orçamento aprovado → parcelar → registrar uma despesa → conferir caixa do dia → checar inadimplência → inspecionar emissão de boleto.

**Pontos de comparação:** contas a receber por paciente com parcelas; formas de pagamento (dinheiro, PIX, cartão com bandeira/parcelas/taxa, boleto, convênio); baixa de pagamento parcial; caixa diário com abertura/fechamento; lançamento de despesa com categoria e recorrência; múltiplas contas bancárias e extrato; emissão de boleto com multa/juros configuráveis; conciliação/baixa automática; transferências e saldo a receber; painel de inadimplência com régua de cobrança; comissão por dentista com regra de taxa; faturamento por profissional e por procedimento; relatórios financeiros com filtro de período e exportação; nota fiscal.

---

## F10 — Documentos e assinatura digital

**Passos:** emitir receita/atestado para o paciente → assinar digitalmente → enviar → conferir o registro.

**Pontos de comparação:** receituário; atestado; encaminhamento; TCLE e contrato de prestação de serviço; modelos personalizáveis com variáveis do paciente; prescrição digital integrada (ex.: Memed) com base de medicamentos e posologia; assinatura digital com validade jurídica; assinatura do paciente em tela/tablet; envio por WhatsApp/e-mail; documento arquivado no prontuário; relatório/rastreio de assinaturas.

---

## F11 — Relatórios e indicadores

**Passos:** abrir o painel inicial → percorrer cada relatório disponível → aplicar filtro de período e profissional → exportar.

**Pontos de comparação:** indicadores na home (faturamento, consultas do dia, faltas, novos pacientes); análise de consultas e de faltas/no-show; análise de tratamentos (mais vendidos, por dentista); conversão de orçamentos; pacientes sem consulta agendada; novos cadastros por origem/indicação; relatório de assinaturas; filtros (período, profissional, unidade); exportação CSV/XLSX/PDF; geração assíncrona para volume grande; gráficos atualizados em tempo real.

---

## F12 — Operação, permissões e extras

**Passos:** revisar configurações da clínica → criar usuário com perfil restrito → validar o que ele não pode ver → percorrer os módulos acessórios.

**Pontos de comparação:** perfis de acesso (dono, dentista, secretária, gerente) com permissão por módulo; usuários ilimitados; multi-unidade com troca de clínica na mesma conta; estoque (itens, entrada/saída, alerta de mínimo, custo); laboratório de prótese (cadastro, ordem de serviço, prazo); convênios com tabela própria; chat interno da equipe; tarefas/lista de pendências; NPS/pesquisa de satisfação; tema claro/escuro; autoatendimento de assinatura (trocar cartão, ver faturas); app iOS/Android; site/página pública da clínica; backup e exportação dos dados; conformidade LGPD (consentimento, exclusão, log de acesso); acessibilidade e responsividade.

---

## Registro por fluxo

Ao fechar cada fluxo, grave no inventário: todas as linhas com `ref_status`, evidência (caminho do screenshot) e observação sobre estrutura (campos, status, filtros). Anote também o que a referência **não** tem e o app do usuário tem — vira seção de vantagem no relatório.
