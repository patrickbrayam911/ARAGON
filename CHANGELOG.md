# Novidades do ARAGON

Cada versão lista o que mudou para quem usa o painel. A versão instalada aparece no rodapé da barra lateral e em **Configurações → Sobre**.

Para atualizar: `git pull`, depois reinicie o painel (`scripts/painel-servico.sh reiniciar` no Linux, ou feche e abra o `python3 painel/server.py`). Seus dados em `painel/dados/` não mudam.

## [1.1.0] - 2026-12-12

### Automação com aprovação
- **Aprovar envios:** o agente (ou o botão **Gerar rascunhos**) prepara as mensagens como rascunhos; cada uma só sai quando você aprova. Filtros por tipo: Primeiro contato, Follow-up e Resposta.
- **Rascunhos de resposta:** o agente lê a conversa no WhatsApp e prepara a resposta, que aparece com a conversa acima do texto. Vale também para clientes (status Fechado).
- **Buscas agendadas:** repita uma busca nos dias e na hora que escolher.
- **Cartão Hoje** no Início, com o que fazer agora, na ordem.

### Respostas
- **Respostas para tratar no topo do Início**, no mesmo lugar do número do menu, com sugestão de próximo passo.
- **Marcar como lida** (uma a uma ou todas) para "obrigado", figurinha ou despedida: sai da lista sem mudar o funil e volta se a pessoa escrever de novo.
- **Pedido para parar** aparece em vermelho, com **Bloquear número**. Não dá para marcar como lida por engano.
- Áudio, figurinha e imagem aparecem com o nome do tipo, em português.
- Respostas automáticas do WhatsApp Business ficam separadas: não avisam, não contam no Desempenho e não impedem o follow-up.
- **Aviso na área de trabalho** quando alguém responde (Linux e macOS). `PAINEL_AVISOS=0` desliga.
- **Vincular conversa à mão** quando o WhatsApp guarda a conversa sem o telefone.

### Prioridade e ritmo
- **Pontuação de leads (0 a 100)**, com o motivo de cada ponto: sem site próprio, WhatsApp, nota, avaliações e a taxa de resposta real do nicho. Coluna **Pontos** e filtro **Prioridade 70+** em Leads; os rascunhos seguem essa ordem.
- **Horário de envio** (Configurações): fora dos dias e horas escolhidos, primeiro contato e follow-up pedem um clique a mais. Padrão: segunda a sexta, das 9h às 18h. Respostas saem a qualquer hora.
- **Prazo do follow-up:** cada rascunho mostra até quando o follow-up vale (14 dias). Os que estão perto do fim vão para o começo da fila e aparecem no cartão Hoje.

### Clientes e pagamentos
- Tela **Clientes**: projetos vendidos, parcelas, recebido no mês, a receber e atrasado.
- Registrar pagamento (inclusive parcial), desfazer, reparcelar e preparar lembrete de pagamento como rascunho.

### Busca mais resistente
- Se o motor do Google Maps travar no meio da busca, o painel aproveita o que já foi coletado, reinicia o motor sozinho (precisa de permissão para usar o Docker) e segue a fila.
- `POST /api/buscas/{id}/recuperar` reimporta uma busca com erro sem ir de novo ao Google.

### Aparência
- Novo ícone: uma aranha com abdômen de pino de mapa, também na aba do navegador.
- Barra lateral, cartões e botões revistos, mantendo o vermelho; foco visível pelo teclado e respeito a "reduzir movimento".

### Segurança e privacidade
- Trava no git (`.githooks/`) contra dado pessoal em commit e push. Ative com `git config core.hooksPath .githooks`.
- Número sem WhatsApp dá aviso claro, sem contar no limite do dia.

## [1.0.0] - 2026-12-04

Primeira versão pública: coleta no Google Maps pelo motor `gosom/google-maps-scraper`, painel CRM local com funil, fila do dia, envio individual pela Evolution API (opcional), aba Mensagens, follow-up único, Desempenho, números bloqueados e backup diário.
