#!/usr/bin/env python3
"""Gera uma base de DEMONSTRAÇÃO para o painel, com empresas inventadas.

Serve para experimentar o ARAGON sem dados reais e para as capturas do README.
Nomes, telefones e sites são fictícios: os telefones usam a faixa (48) 90000-0xxx, que não
existe, e os sites ficam em example.com (domínio reservado para exemplos).

Uso (numa cópia separada do projeto, nunca na pasta com os seus leads):
    git clone https://github.com/patrickbrayam911/ARAGON.git aragon-demo
    cd aragon-demo
    python3 scripts/demo_dados.py              # cria painel/dados/ com a demonstração
    PAINEL_PORT=8091 python3 painel/server.py  # abre o painel em http://localhost:8091
    python3 scripts/demo_dados.py --rascunhos http://localhost:8091   # com o painel aberto: rascunhos e clientes

O script se recusa a escrever numa pasta painel/dados/ que já tenha leads.
"""
import json, os, random, sys, time, unicodedata, urllib.request, uuid

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DADOS = os.path.join(RAIZ, "painel", "dados")
DIA = 86400
rnd = random.Random(42)
agora = time.time()

CIDADE, UF = "Florianópolis", "SC"
BAIRROS = ["Centro", "Trindade", "Itacorubi", "Coqueiros", "Estreito", "Campeche", "Lagoa da Conceição",
           "Ingleses", "Córrego Grande", "Saco dos Limões", "Santa Mônica", "Canasvieiras"]
NICHOS = {
    "clínicas odontológicas": ("Dentista", ["Odonto Sorriso Leve", "Clínica Dente Forte", "Odontologia Maré Alta", "Sorria Ilha Odonto",
                                            "Clínica Dental Farol", "Odonto Bem Viver", "Implante & Cia", "Dentes da Lagoa",
                                            "Clínica Sorriso Sul", "Odonto Vida Plena", "Consultório Dr. Exemplo", "Ortodontia Ponte Velha"]),
    "academias": ("Academia", ["Academia Pulso", "Studio Corpo Ativo", "Ilha Fitness", "Força Total Academia", "Box Maré Cross",
                               "Academia Movimento", "Studio Pilates Brisa", "Arena Treino", "Academia Energia Sul",
                               "Espaço Funcional Norte", "Studio Equilíbrio", "Academia Onda Forte"]),
    "pet shops": ("Pet shop", ["Pet Amigo Fiel", "Bicho Feliz Pet", "Patas da Ilha", "Pet Center Coqueiros", "Au Au Banho e Tosa",
                               "Mundo Pet Trindade", "Toca do Gato", "Pet Lagoa", "Casa do Focinho", "Pet Shop Estrela",
                               "Clube dos Pets", "Rabo Abanando"]),
    "salões de beleza": ("Salão de beleza", ["Salão Bela Ilha", "Espaço Cachos", "Studio Hair Mar", "Salão Charme Sul",
                                             "Beleza da Lagoa", "Espaço Glamour", "Salão Raiz", "Studio Brilho",
                                             "Salão Flor de Lis", "Cabelos & Cia", "Espaço Leveza", "Salão Encanto"]),
}
STATUS = ["novo"] * 26 + ["contatado"] * 12 + ["respondeu"] * 5 + ["reuniao"] * 2 + ["proposta"] * 2 + ["fechado"] * 2 + ["descartado"] * 2


def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return "".join(c for c in t if c.isalnum())


def grava(nome, obj):
    caminho = os.path.join(DADOS, nome)
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


def gerar():
    if os.path.exists(os.path.join(DADOS, "leads.json")):
        with open(os.path.join(DADOS, "leads.json"), encoding="utf-8") as f:
            if json.load(f):
                sys.exit("painel/dados/ já tem leads. Rode a demonstração numa cópia separada do projeto.")
    leads, mensagens, buscas = {}, {}, []
    status = STATUS[:]
    rnd.shuffle(status)
    n = 0
    for nicho, (cat, nomes) in NICHOS.items():
        bid = uuid.uuid4().hex
        criado = agora - rnd.randint(9, 13) * DIA
        ids = []
        for nome in nomes:
            fim = f"{n:03d}"
            tel = f"5548900000{fim}"
            st = status[n % len(status)]
            n += 1
            lid = f"demo-{slug(nome)[:20]}-{fim}"
            tem_site = rnd.random() < .35
            l = {"id": lid, "nome": nome, "categoria": cat, "telefone": f"(48) 90000-0{fim}", "tel_digitos": tel,
                 "tel_tipo": "celular", "whatsapp": tel, "whatsapp_origem": "telefone", "email": "",
                 "site": f"https://{slug(nome)}.example.com" if tem_site else "", "instagram": "", "facebook": "",
                 "linkedin": "", "endereco": f"Rua Exemplo, {rnd.randint(10, 990)} - {rnd.choice(BAIRROS)}",
                 "bairro": rnd.choice(BAIRROS), "cidade": CIDADE, "uf": UF, "cep": "", "nota": round(rnd.uniform(3.8, 5.0), 1),
                 "avaliacoes": rnd.choice([4, 9, 18, 27, 41, 63, 88, 120, 210]), "maps": "", "fechado": False,
                 "status": st, "obs": "", "buscas": [bid], "criado_em": criado, "atualizado_em": criado,
                 "ultimo_contato": None, "nicho": nicho,
                 "historico": [{"t": criado, "tipo": "criado", "txt": f"Encontrado na busca “{nicho}”"}]}
            if st != "novo":
                env = agora - rnd.randint(3, 8) * DIA - rnd.randint(0, 6) * 3600
                mid = uuid.uuid4().hex[:12].upper()
                texto = f"Olá, tudo bem? Encontrei a {nome} no Google Maps aqui em {CIDADE} e queria conversar rapidinho sobre uma ideia para trazer mais clientes. Posso te mandar?"
                mensagens[mid] = {"id": mid, "lead_id": lid, "texto": texto, "enviado_em": env, "status": "READ",
                                  "status_em": env + 600, "chat_jid": f"{tel}@s.whatsapp.net", "respostas": [], "verificado_em": agora}
                l["historico"].append({"t": env, "tipo": "whatsapp", "txt": "Mensagem enviada pela fila"})
                l["ultimo_contato"] = env
                l["atualizado_em"] = env
            if tem_site and n % 4:   # avaliação de site fictícia (o domínio example.com não é aberto de verdade)
                probs = rnd.choice([[], ["Não tem botão de WhatsApp"],
                                    ["Ainda tem texto de exemplo do tema (“Lorem ipsum”)", "Não tem botão de WhatsApp"]])
                l["site_check"] = {"t": agora - DIA, "url": l["site"], "status": 200, "abre": True, "https": True,
                                   "whatsapp": "Não tem botão de WhatsApp" not in probs, "celular": True,
                                   "modelo": ["Lorem ipsum"] if len(probs) > 1 else [], "problemas": probs}
            if n % 3:   # alguns ficam sem conferir, para os botões da tela Leads aparecerem com pendentes
                l["wa_check"] = {"t": agora - DIA, "numero": tel, "existe": True}
            if st == "proposta":
                dia = time.strftime("%Y-%m-%d", time.localtime(agora - rnd.randint(1, 5) * DIA))
                l["proposta"] = {"valor": rnd.choice([60000, 120000, 250000]), "descricao": "Site profissional", "enviada_em": dia}
            leads[lid] = l
            ids.append(lid)
        buscas.append({"id": bid, "criado_em": criado, "estado": "concluida", "etapa": "Concluída",
                       "parametros": {"nichos": [nicho], "cidade": CIDADE, "uf": UF, "bairro": "", "tamanho": "padrao",
                                      "redes": True, "sem_site": False},
                       "jobs_motor": [], "avisos": [], "lead_ids": ids, "progresso": None, "iniciado_em": criado,
                       "parcial": len(ids), "atualizado_em": criado + 400, "cancelar": False, "novos": len(ids),
                       "concluido_em": criado + 400, "total": len(ids), "com_whatsapp": len(ids), "com_email": 0,
                       "sem_site": sum(1 for i in ids if not leads[i]["site"])})

    # Respostas: quem está adiante no funil respondeu; algumas ainda esperam você.
    respostas = {"respondeu": ["Quanto custaria um site para a gente?", "Pode me mandar um exemplo?",
                               "Oi! Tenho interesse sim, me explica melhor.", "Obrigado pelo contato!",
                               "Qual seria o prazo para ficar pronto?"],
                 "reuniao": ["Pode me ligar amanhã de manhã?", "Vamos marcar uma conversa na quinta?", "Pode sim, me liga às 15h."],
                 "fechado": ["Fechado! Pode começar.", "Combinado, vamos fazer."],
                 "descartado": ["Já temos site, obrigado.", "Não tenho interesse, obrigado."]}
    uso = {k: 0 for k in respostas}
    for m in mensagens.values():
        l = leads[m["lead_id"]]
        lista = respostas.get(l["status"])
        if not lista:
            continue
        txt = lista[uso[l["status"]] % len(lista)]
        uso[l["status"]] += 1
        t = m["enviado_em"] + rnd.randint(2, 30) * 3600
        if l["status"] == "respondeu":
            t = agora - rnd.randint(1, 20) * 3600
        m["respostas"].append({"id": uuid.uuid4().hex[:16].upper(), "t": t, "texto": txt})
        m["status"] = "READ"
        l["historico"].append({"t": t, "tipo": "resposta", "txt": f"Respondeu no WhatsApp: {txt}"})
        if l["status"] in ("reuniao", "fechado", "descartado"):   # já tratado: houve retorno seu depois
            l["historico"].append({"t": t + 1800, "tipo": "whatsapp", "txt": "Respondido pelo celular"})
        if l["status"] == "descartado":
            l["obs"] = "Respondeu que já tem site ou fornecedor"

    os.makedirs(os.path.join(DADOS, "buscas"), exist_ok=True)
    grava("leads.json", leads)
    grava("mensagens.json", mensagens)
    grava("bloqueados.json", {})
    grava("rascunhos.json", {})
    for b in buscas:
        grava(os.path.join("buscas", f"{b['id']}.json"), b)
    print(f"Demonstração criada: {len(leads)} leads, {len(mensagens)} mensagens e {len(buscas)} buscas em {DADOS}")


def api(base, metodo, rota, corpo=None):
    r = urllib.request.Request(base + rota, json.dumps(corpo).encode() if corpo is not None else None,
                               {"Content-Type": "application/json"}, method=metodo)
    with urllib.request.urlopen(r) as f:
        return json.loads(f.read())


def rascunhos_e_clientes(base):
    """Com o painel de demonstração aberto: rascunhos para aprovar e clientes com parcelas."""
    if "localhost" not in base and "127.0.0.1" not in base:
        sys.exit("Use só com um painel local de demonstração.")
    if not all(l["id"].startswith("demo-") for l in api(base, "GET", "/api/leads")):
        sys.exit("Esse painel tem leads que não são da demonstração. Nada foi alterado.")
    textos = ["Oi, pessoal da {n}! Vi vocês no Google com ótimas avaliações, mas não achei um site. Posso mostrar uma ideia rápida?",
              "Olá, {n}! Ajudo negócios de {c} a aparecer melhor no Google. Se fizer sentido, te mando um exemplo.",
              "Oi! Encontrei a {n} no Maps e queria sugerir uma página simples com agendamento. Posso te mostrar?",
              "Olá, tudo bem? Trabalho com sites para {c}. Se não for o momento, é só avisar que não insisto.",
              "Oi, {n}! Montei um exemplo de página para negócios como o de vocês. Quer dar uma olhada?",
              "Olá! Vi que a {n} tem nota alta no Google. Um site próprio ajudaria a converter essas visitas. Posso explicar?"]
    itens = [{"lead_id": c["id"], "tipo": "primeiro", "motivo": c["motivo"],
              "texto": textos[i % len(textos)].format(n=c["nome"], c=c["cidade"])}
             for i, c in enumerate(api(base, "GET", "/api/candidatos?tipo=primeiro&n=6"))]
    itens += [{"lead_id": c["id"], "tipo": "followup", "motivo": c["motivo"],
               "texto": f"Oi, tudo bem? Passando para retomar a mensagem sobre a {c['nome']}. Se não for o momento, sem problema."}
              for c in api(base, "GET", "/api/candidatos?tipo=followup&n=3")]
    r = api(base, "POST", "/api/rascunhos", {"itens": itens})
    clientes = [l for l in api(base, "GET", "/api/leads") if l["status"] == "fechado"]
    hoje = time.strftime("%Y-%m-%d")
    if clientes:
        p = api(base, "POST", f"/api/leads/{clientes[0]['id']}/projetos",
                {"descricao": "Site institucional", "valor": "1.200,00", "parcelas": 3,
                 "primeiro_vencimento": time.strftime("%Y-%m-%d", time.localtime(agora - 20 * DIA))})
        api(base, "POST", f"/api/projetos/{p['projeto']['id'] if 'projeto' in p else p['id']}/parcelas/1/pagar", {})
    if len(clientes) > 1:
        p = api(base, "POST", f"/api/leads/{clientes[1]['id']}/projetos",
                {"descricao": "Landing page com agendamento", "valor": "700,00", "parcelas": 1, "primeiro_vencimento": hoje})
    print(f"{len(r['criados'])} rascunhos e {len(clientes[:2])} clientes criados.")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--rascunhos":
        rascunhos_e_clientes(sys.argv[2].rstrip("/"))
    else:
        gerar()
