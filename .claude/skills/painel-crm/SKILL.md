---
name: painel-crm
description: Opera o CRM de prospecção local (painel/) deste kit pela API em localhost:8090. Use sempre que o usuário falar de leads, CRM, funil, prospecção, "quem eu devo chamar hoje", mensagem de WhatsApp para um lead, mudar status (novo, contatado, respondeu, reunião, fechado, descartado), anotar contato, relatório do funil ou rodar uma busca de negócios por nicho e cidade. Use também quando ele pedir "monte a lista de hoje" ou "prepare as mensagens", mesmo sem citar o painel. Para a coleta bruta no Google Maps sem o painel, use a skill google-maps-scraper.
---

# Painel CRM (prospecção local)

O painel é um servidor Python (só biblioteca padrão) que guarda os leads, o funil e o histórico de contato, e dispara buscas no motor do Google Maps (Docker, porta 8080). Você opera tudo pela API HTTP. A interface web (`painel/index.html`) mostra os mesmos dados ao usuário.

## Regra de ouro: você prepara, o usuário envia

O painel **não envia mensagens**. O botão de WhatsApp da interface só abre um link `wa.me` com o texto preenchido, e o envio é um clique humano. Portanto:

- Nunca diga que enviou uma mensagem. Diga que **preparou** o texto e o link.
- Só registre um evento `whatsapp` depois que o usuário confirmar que enviou. Esse registro move o lead de `novo` para `contatado` automaticamente.
- Nunca marque `fechado` sem confirmação explícita dele.
- Se o lead pedir para não receber mais mensagens, marque `descartado` e escreva o motivo na observação.

## Antes de começar

```bash
curl -s http://localhost:8090/api/status      # {"motor": true, "fila": 0}
```

- Sem resposta: inicie o painel em segundo plano (`run_in_background: true`):
  `python3 painel/server.py --sem-navegador`
- `"motor": false`: o Docker está parado. Rode `docker compose up -d` e confira de novo.
- A porta vem de `PAINEL_PORT` (padrão 8090). O servidor escuta só em localhost e não tem autenticação. Nunca exponha na internet.

## API

Base: `http://localhost:8090`. Corpo sempre JSON (`-H 'Content-Type: application/json'`).

| Método e rota | Para quê |
|---|---|
| `GET /api/status` | Motor no ar e tamanho da fila |
| `GET /api/inicio` | Resumo: total, com WhatsApp, sem site, contagem por status, contatos e novos na semana, top cidades e categorias, últimos eventos |
| `GET /api/leads` | Todos os leads (sem o histórico, só `n_hist`) |
| `GET /api/leads/{id}` | Um lead completo, com `historico` |
| `PATCH /api/leads/{id}` | `{"status": "...", "obs": "..."}` (qualquer um dos dois) |
| `POST /api/leads/{id}/evento` | `{"tipo": "whatsapp\|ligacao\|email\|nota", "txt": "..."}` |
| `POST /api/leads/lote` | `{"ids": [...], "status": "..."}` muda o status de vários |
| `GET /api/config` | Modelos de mensagem (`templates`), `padrao`, `auto_contatado` |
| `PUT /api/config` | Substitui os modelos (envie a lista completa) |
| `GET /api/municipios` | Municípios aceitos: `n` (nome), `uf`, `ddd`, `cap` |
| `POST /api/buscas` | Cria busca (veja abaixo) |
| `GET /api/buscas` e `GET /api/buscas/{id}` | Estado das buscas |
| `POST /api/buscas/{id}/cancelar` ou `/repetir` | Cancela ou refaz |
| `DELETE /api/buscas/{id}` | Apaga a busca. Mantém leads já trabalhados, a menos que use `?leads=apagar` |

Status válidos do funil: `novo`, `contatado`, `respondeu`, `reuniao`, `fechado`, `descartado`.

### Campos de um lead

`id` (place_id do Google), `nome`, `categoria`, `telefone`, `tel_digitos`, `tel_tipo` (`celular`, `fixo`, `0800` ou vazio), `whatsapp` (dígitos com 55, vazio se não houver), `whatsapp_origem` (`telefone` ou `site`), `email`, `site`, `instagram`, `facebook`, `linkedin`, `endereco`, `bairro`, `cidade`, `uf`, `cep`, `nota`, `avaliacoes`, `maps`, `fechado` (o negócio fechou as portas), `status`, `obs`, `buscas`, `criado_em`, `atualizado_em`, `ultimo_contato` (timestamps em segundos), `nicho`.

## Fluxos

### 1. Prospectar (nova busca)

```bash
curl -s -X POST localhost:8090/api/buscas -H 'Content-Type: application/json' -d '{
  "nichos": "clínica odontológica, dentista",
  "cidade": "Curitiba", "uf": "PR",
  "tamanho": "padrao", "redes": true
}'
```

- `nichos`: até 10, separados por vírgula, ponto e vírgula ou quebra de linha.
- `cidade` e `uf` obrigatórios. Confira o nome em `/api/municipios`. `bairro` é opcional.
- `tamanho`: `rapida` (depth 1), `padrao` (depth 5), `completa` (depth 10) ou `cidade` (grade 3x3, cobre a cidade toda e demora mais).
- As buscas rodam **uma por vez** na fila, de propósito. Não crie várias em paralelo para "acelerar": aumenta o risco de o Google bloquear o IP.
- Antes de uma busca grande (`completa`, `cidade`, muitos nichos), avise uma vez que pode demorar e que uso pesado sem proxy pode limitar o IP temporariamente. Depois prossiga.
- Acompanhe com `GET /api/buscas/{id}` em **segundo plano** (`run_in_background: true`), sem `sleep` em primeiro plano. Estados: `na_fila`, `rodando`, `concluida`, `erro`, `cancelada`. Em `erro`, o campo `etapa` traz o motivo (por exemplo, Docker fora do ar).
- Ao concluir, o resumo traz `total`, `novos`, `com_whatsapp`, `com_email` e `sem_site`. Reporte esses números.

### 2. Escolher quem chamar hoje

Busque `GET /api/leads` e filtre com Python ou `jq`. Critério padrão, do melhor para o pior:

1. `status == "novo"`, `whatsapp` preenchido, `fechado == false`
2. Dentro desses, `site` vazio primeiro (maior chance de precisar de site), depois `nota` alta e muitas `avaliacoes` (negócio ativo, com dinheiro para investir)
3. Ignore `tel_tipo` `0800` e leads sem `whatsapp` (ofereça ligar ou mandar email se houver `email`)

Entregue uma lista curta (padrão: 10 leads, ou o número que o usuário pedir) com nome, bairro, nota e o motivo da prioridade. Não despeje a base inteira no chat.

### 3. Preparar a mensagem

1. Leia os modelos em `GET /api/config`. Use o `padrao`, ou o modelo `sem_site` para leads sem site.
2. Preencha você mesmo os marcadores `{nome}`, `{cidade}`, `{bairro}` e `{categoria}` (em minúsculas) com os dados do lead. O servidor não faz isso, só a interface.
3. Gere o link: `https://wa.me/<whatsapp>?text=<texto com URL encoding>`.
4. Se o usuário pedir um texto sob medida, adapte o modelo ao lead (cite algo real: bairro, nota, falta de site). Nada de elogio inventado.
5. Entregue: nome do lead, mensagem final e o link. Pare aí.

Se o usuário for enviar vários, indique a **Fila do dia** em `http://localhost:8090/fila`: ela mostra um lead por vez, abre o WhatsApp com o texto pronto, registra o contato no botão "Enviei, próximo" e respeita limite diário e intervalo. Nesse caso, não registre os eventos você mesmo: a página já faz isso.

### 4. Registrar o que aconteceu

```bash
# depois que o usuário disser que enviou
curl -s -X POST localhost:8090/api/leads/$ID/evento -H 'Content-Type: application/json' \
  -d '{"tipo":"whatsapp","txt":"Modelo: sem_site"}'
# resposta do lead
curl -s -X PATCH localhost:8090/api/leads/$ID -H 'Content-Type: application/json' \
  -d '{"status":"respondeu","obs":"Pediu orçamento de landing page"}'
```

Em `obs`, o texto novo **substitui** o anterior (limite de 2000 caracteres). Leia o lead antes e acrescente em vez de apagar. Para anotações avulsas, prefira `evento` com `tipo: "nota"`, que só acumula no histórico.

### 5. Relatório do funil

Use `GET /api/inicio`. Apresente em poucas linhas: total de leads, contagem por status, contatos e novos da semana, e os leads em `respondeu` ou `reuniao` que estão parados (compare `ultimo_contato` com a data de hoje). Sugira o próximo passo concreto para cada um.

## Limites e cuidados

- **Ritmo de contato:** proponha lotes pequenos por dia (sugestão: 20 a 30 mensagens) com variação no texto. Mensagens iguais em massa levam a bloqueio do número de WhatsApp.
- **Dados pessoais:** telefones e emails raspados são dados pessoais (LGPD). Resuma no chat, não cole listas grandes. Os arquivos em `painel/dados/` ficam fora do git e devem continuar assim.
- **Descadastro:** inclua nos modelos uma saída fácil ("se não fizer sentido, é só avisar que não incomodo mais") e respeite pedidos de parada na hora.
- **Escopo:** o painel coleta listagens públicas de negócios. Não use para vigiar pessoas físicas nem para spam.
- **Nada de inventar:** se um campo estiver vazio (sem email, sem site), diga que está vazio. Não deduza.
