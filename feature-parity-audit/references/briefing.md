# Briefing: as sete perguntas

Para a auditoria Codental as respostas já estão no `SKILL.md` (seção "Fase 0"). Use este arquivo ao reaproveitar a skill para **outro par referência/app**.

Pergunte com `AskUserQuestion`, uma por bloco, antes de abrir o navegador.

| # | Pergunta | O que a resposta muda |
|---|---|---|
| 1 | Tem conta própria na referência? Trial ou assinatura, qual plano, e por quanto tempo? | Define o que é gap real e o que é gating de plano. Acesso temporário reforça o hábito de capturar evidência antes de concluir, para a auditoria sobreviver a interrupção |
| 2 | URL/porta do app + credenciais de teste e perfis existentes | Define alvo e cobertura de permissões. Perfil sem padrão definido transforma a matriz de permissões em entregável |
| 3 | Quais módulos priorizam? | Define a ordem das fatias |
| 4 | Pode criar registros nos dois lados ou só observar? | Criar registros revela validações, status e automações; só observar limita a auditoria à superfície |
| 5 | Pode disparar mensagem real (WhatsApp/SMS/e-mail) para os fluxos de confirmação? | Se não, mensageria é auditada por inspeção de configuração e nada é enviado |
| 6 | Mobile entra? Por fluxo ou como passe final? | Muda viewport e o custo de cada fatia |
| 7 | Onde gravar a saída e o que versionar? | Define `audit/` e o `.gitignore` |

Depois de coletar: escreva as decisões no `SKILL.md` (ou num bloco de briefing próprio) para nenhuma sessão futura repetir as perguntas, confirme por escrito com o usuário e só então comece.

## Decisões que não se pergunta

Estas valem sempre, independente do briefing: conta própria, zero dado real de paciente, nada destrutivo em dado de terceiro, ritmo humano, e comparar funcionalidade sem copiar código ou asset. Se o usuário pedir o contrário, recuse e explique.
