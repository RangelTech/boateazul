"""Plano de 21 dias da VolupIA (spec 105/106): conteúdo e PDF de cada porta do funil.

Portas: durar (ejaculação precoce), erecao, libido, casal, pornografia. Bump: Guia do casal, 30 encontros.
Regras: só +18, sem remédio nem dose, sem promessa de resultado. Tom direto, sem sermão (pedido do Lucas, 15/12):
só uma nota curta de segurança no fim do plano de ereção.
"""
from __future__ import annotations

import datetime as dt
import html
import re
from pathlib import Path

from .conteudo21 import C as CONTEUDO, ENCONTROS30

RAIZ = Path(__file__).resolve().parent.parent
FONTES = Path(__file__).resolve().parent / "fontes"
PORTAS = ("durar", "erecao", "libido", "casal", "pornografia")
COM_PARCERIA = ("namoro", "casado", "ficando")


class DadoInvalido(ValueError):
    pass


def e(x) -> str:
    return html.escape(str(x))


def _lista(v) -> list[str]:
    if isinstance(v, list):
        return [str(x) for x in v]
    return [x.strip() for x in str(v or "").split(",") if x.strip()]


def pessoa(lead: dict) -> dict:
    """Valida as respostas do quiz e devolve o perfil usado no plano."""
    d = dict(lead.get("respostas") or {})
    porta = lead.get("porta")
    if porta not in PORTAS:
        raise DadoInvalido("Plano não encontrado.")
    nome = re.sub(r"\s+", " ", str(d.get("nome") or (lead.get("dados") or {}).get("nome") or "")).strip().title()
    if len(nome) < 2:
        raise DadoInvalido("Escreva o seu nome para montar o plano.")
    if d.get("maior") != "sim":
        raise DadoInvalido("Este plano é só para maiores de 18 anos.")
    try:
        idade = int(re.sub(r"\D", "", str(d.get("idade", ""))) or 0)
    except ValueError:
        idade = 0
    if idade < 18:
        raise DadoInvalido("Este plano é só para maiores de 18 anos.")
    if idade > 99:
        raise DadoInvalido("Confira a sua idade.")
    sexo = d.get("sexo") or ("m" if porta in ("durar", "erecao") else "")
    p = {k: v for k, v in d.items() if k not in ("email", "whatsapp", "telefone")}
    p.update(porta=porta, nome=nome, primeiro=nome.split()[0].capitalize(), idade=idade, sexo=sexo,
             relacao=d.get("relacao") or ("casado" if porta == "casal" else "solteiro"))
    p["dupla"] = p["relacao"] in COM_PARCERIA or porta == "casal"
    for k in ("saude", "causa", "pesa", "quando", "afeta"):
        p[k] = _lista(d.get(k))
    p["parceiro"] = re.sub(r"\s+", " ", str(d.get("parceiro", ""))).strip()[:40]
    return p


# ------------------------------------------------------------------------------------------------ exercícios
EXER = {
    "respiracao": ("Respiração 4-6", "5 minutos, a qualquer hora",
                   ["Sente ou deite com uma mão na barriga.", "Puxe o ar pelo nariz contando 4, enchendo a barriga (o peito quase não mexe).",
                    "Solte pela boca contando 6, devagar.", "Repita por 5 minutos. A expiração mais longa acalma o corpo e baixa a pressa."]),
    "kegel": ("Contração do assoalho pélvico (Kegel)", "10 repetições, 2 vezes ao dia",
              ["Ache o músculo: é o que você usaria para segurar o xixi e o pum ao mesmo tempo.",
               "Contraia puxando para dentro e para cima por 3 segundos, sem apertar glúteo nem barriga.",
               "Solte por completo por 3 segundos. Respire o tempo todo.", "Não treine fazendo xixi: só use isso uma vez para achar o músculo."]),
    "reverso": ("Relaxamento do assoalho (Kegel reverso)", "10 repetições depois do Kegel",
                ["Na expiração, solte a região como se fosse começar o xixi, sem empurrar com força.",
                 "Sinta a base da pelve ficar mais macia e pesada.", "É esse relaxamento que você vai usar quando a excitação subir rápido."]),
    "escala": ("Escala de excitação de 0 a 10", "use em todo treino",
               ["0 é nada, 10 é o orgasmo. O ponto sem volta costuma ficar perto do 8.",
                "Durante o estímulo, pergunte a si mesmo em que número está.", "O treino é passar mais tempo entre 5 e 7 sem chegar ao 8."]),
    "paravolta": ("Para-e-volta", "3 ciclos por treino, 3 a 4 vezes por semana",
                  ["Sozinho, com estímulo lento, suba até 6 ou 7 na escala.", "Pare todo o estímulo, respire 4-6 e faça o relaxamento do assoalho.",
                   "Espere baixar para 3 ou 4 (de 30 segundos a 1 minuto) e recomece.", "Depois do 3º ciclo, pode terminar normalmente."]),
    "pressao": ("Técnica de pressão", "em 1 ou 2 dos ciclos",
                ["Ao chegar no 7, segure o pênis com polegar e indicador logo abaixo da cabeça.",
                 "Aperte com firmeza, sem dor, por 3 a 5 segundos, até a vontade baixar.", "Solte, respire, espere 30 segundos e recomece."]),
    "sensacoes": ("Foco nas sensações", "15 minutos para cada um",
                  ["Um toca, o outro só recebe e diz o que é bom. Depois trocam.",
                   "Fase 1: sem tocar seios e genitais. Fase 2: pode tocar tudo, sem buscar orgasmo nem penetração.",
                   "Preste atenção na temperatura, na textura e na pressão do toque, não no resultado.",
                   "É uma técnica clássica da terapia sexual (Masters e Johnson) para tirar a ansiedade do caminho."]),
    "aerobico": ("Aeróbico", "30 a 40 minutos, 4 vezes por semana",
                 ["Caminhada rápida, bicicleta, corrida leve ou dança: o ritmo em que dá para falar, mas não cantar.",
                  "Comece com 30 minutos e chegue a 40 na 3ª semana.",
                  "A ereção depende de vasos saudáveis: atividade aeróbica regular está entre as mudanças com mais evidência."]),
    "onda": ("Surfar a vontade", "10 minutos, sempre que a vontade vier",
             ["Quando a vontade aparecer, diga para si: \"é só uma vontade, ela passa\".", "Note onde ela aparece no corpo e dê uma nota de 0 a 10.",
              "Respire 4-6 e observe a nota a cada 2 minutos: ela sobe, chega num pico e desce, como uma onda.",
              "Se depois de 10 minutos ainda estiver forte, troque de lugar e faça uma das suas alternativas."]),
    "conversa": ("20 minutos sem tela", "todo dia",
                 ["Celulares longe. Cada um fala 10 minutos sobre o dia de verdade, não sobre a logística da casa.",
                  "Quem ouve só pergunta e mostra que entendeu. Nada de conselho, a não ser que peçam."]),
    "simnao": ("Lista sim, não, talvez", "uma vez, cada um sozinho",
               ["Cada um escreve, sem mostrar, o que topa (sim), o que não topa (não) e o que toparia conversar (talvez).",
                "Juntem só os sim e talvez em comum. O \"não\" do outro não se discute nem se cobra.",
                "Escolham um item em comum para a próxima semana."]),
}


# ------------------------------------------------------------------------------------------------ dias de cada porta
def _dias_durar(p: dict) -> list[tuple[str, str]]:
    s1 = [("Respiração e músculo", "Respiração 4-6 por 5 minutos. Ache o músculo do assoalho e faça 10 contrações de 3 segundos."),
          ("Contrair e soltar", "Kegel 10x de manhã e à noite. Depois de cada série, 10 relaxamentos (Kegel reverso)."),
          ("Conhecer a escala", "Estímulo bem lento, sozinho, só observando a escala. Pare no 5 e não termine. Objetivo: conhecer os números."),
          ("Mais tempo no músculo", "Kegel segurando 5 segundos, 10x, 2 vezes. Faça a respiração 4-6 durante um momento de excitação leve."),
          ("Primeiro para-e-volta", "Um ciclo: suba até 6, pare, respire, espere baixar para 3. Depois pode terminar."),
          ("Dois ciclos", "Para-e-volta com 2 ciclos. Repare quanto tempo leva para baixar de 6 para 3."),
          ("Descanso ativo", "Só Kegel e respiração. Preencha o registro da semana 1.")]
    s2 = [("Três ciclos", "Para-e-volta com 3 ciclos, estímulo mais lento que na semana passada."),
          ("Técnica de pressão", "Use a técnica de pressão em 2 dos 3 ciclos e compare com a pausa simples."),
          ("Kegel rápido", "15 contrações rápidas (1 s contrai, 1 s solta) + 10 longas de 10 segundos."),
          ("Baixar sem parar", "Em vez de parar, só diminua o ritmo e solte o assoalho na expiração. Fique entre 5 e 7."),
          ("Mais intensidade", "Use lubrificante para um estímulo mais parecido com a relação. Fique 10 minutos entre 6 e 7."),
          ("Atenção no corpo", "15 minutos entre 6 e 7, prestando atenção na sensação em vez de pensar em \"não posso terminar\"."),
          ("Revisão", "Anote no registro quanto tempo ficou entre 6 e 7 hoje e no dia 1.")]
    if p["dupla"]:
        s3 = [("Conversa", "Conte à pessoa que está com você que está treinando controle. Combinem uma palavra de pausa."),
              ("Sem penetração", "Foco nas sensações, fase 1, 15 minutos cada um. Sem objetivo além de sentir."),
              ("Para-e-volta a dois", "A pessoa estimula; você avisa no 6, ela pausa, vocês respiram juntos e recomeçam."),
              ("Parado primeiro", "Na penetração, fiquem 1 minuto sem se mexer, respirando. Depois movimentos lentos, pausa no 6."),
              ("Posições que ajudam", "Teste a pessoa por cima controlando o ritmo, ou de lado (conchinha): menos tensão no seu corpo."),
              ("Alternar ritmo", "Lento, pausa, lento. Quando subir rápido, solte o assoalho na expiração em vez de prender."),
              ("Balanço", "Preencha o registro final e escolha a rotina de manutenção.")]
    else:
        s3 = [("Sem as mãos no controle", "Para-e-volta usando só a respiração e o assoalho para baixar, sem parar o estímulo."),
              ("Fantasia", "Treino com a imaginação de uma relação: o estímulo mental sobe a escala mais rápido. Pausas no 6."),
              ("Ritmo variado", "Alterne lento e rápido por 15 minutos, sem passar do 7."),
              ("Sem pressa", "20 minutos de treino, 4 ciclos. Termine só no fim."),
              ("Kegel em pé", "Kegel de 10 segundos em pé e andando: é assim que vai usar na hora."),
              ("Plano para a parceria", "Leia o quadro \"quando houver alguém\" e escreva como vai explicar o treino."),
              ("Balanço", "Preencha o registro final e escolha a rotina de manutenção.")]
    return s1 + s2 + s3


def _dias_erecao(p: dict) -> list[tuple[str, str]]:
    s1 = [("Primeiro treino", "30 minutos de caminhada rápida. É o treino que mais manda sangue para onde importa."),
          ("Músculo da ereção", "Kegel 10x de 3 segundos, de manhã e à noite. O assoalho ajuda a segurar o sangue no pênis."),
          ("Sono", "Aeróbico 30 minutos. À noite: 7 horas de sono, tela desligada 30 minutos antes."),
          ("Álcool", "Kegel segurando 5 segundos. Dia sem álcool: ele atrapalha a ereção na hora e o sono à noite."),
          ("Cigarro e vasos", "Aeróbico 35 minutos. " + ("Escolha a data para parar de fumar e conte para alguém." if p.get("fumo") == "sim"
                                                       else "Siga sem cigarro: ele estreita os vasos que levam sangue ao pênis.")),
          ("O que passa na cabeça", "Respiração 4-6. Escreva os pensamentos que aparecem antes do sexo (\"e se falhar?\")."),
          ("Registro", "Anote: quantas manhãs acordou com ereção esta semana, quantos treinos fez.")]
    if p["dupla"]:
        s2 = [("Semana sem cobrança", "Combine: esta semana não tem penetração. Foco nas sensações, fase 1."),
              ("Força", "Aeróbico 40 minutos. Kegel com 3 contrações fortes de 10 segundos no fim."),
              ("Trocar papéis", "Foco nas sensações, fase 1, quem tocou ontem recebe hoje."),
              ("A ereção volta", "Sozinho: excitação lenta, deixe a ereção ir e voltar sem medo. O corpo aprende que ela volta."),
              ("Fase 2", "Foco nas sensações, fase 2: pode tocar tudo, ainda sem penetração e sem buscar orgasmo."),
              ("Pensamentos", "Aeróbico 40 minutos. Releia o que escreveu no dia 6 e troque cada frase por uma mais justa."),
              ("Conversa", "Contem um ao outro o que foi bom na semana. Preencha o registro.")]
        s3 = [("Ir e voltar a dois", "Fase 2 com a ereção indo e voltando, sem pressa nem comentário sobre ela."),
              ("Corpo", "Aeróbico 40 minutos + Kegel."),
              ("Penetração liberada", "Se acontecer, ótimo; se a ereção baixar, voltem ao toque. Nada é teste."),
              ("Camisinha sem susto", "Treine colocar a camisinha sozinho, com calma, até ficar automático."),
              ("Corpo", "Aeróbico 40 minutos."),
              ("Encontro sem relógio", "30 minutos ou mais de preliminares antes de pensar em penetração."),
              ("Balanço", "Registro final e rotina de manutenção.")]
    else:
        s2 = [("Sem tela", "Esta semana a excitação vem da imaginação, não de vídeo. Kegel 2x."),
              ("Força", "Aeróbico 40 minutos. Kegel com 3 contrações fortes de 10 segundos no fim."),
              ("A ereção volta", "Excitação lenta, deixe a ereção ir e voltar sem medo. O corpo aprende que ela volta."),
              ("Atenção no corpo", "Estímulo lento por 15 minutos prestando atenção nas sensações, não na rigidez."),
              ("Repetir", "Ir e voltar de novo, agora com a camisinha (se ela é um problema para você)."),
              ("Pensamentos", "Aeróbico 40 minutos. Releia o que escreveu no dia 6 e troque cada frase por uma mais justa."),
              ("Registro", "Anote ereções da manhã e treinos da semana.")]
        s3 = [("Corpo", "Aeróbico 40 minutos + Kegel."), ("Ir e voltar", "Treino de 20 minutos com a ereção indo e voltando."),
              ("Sono e álcool", "Repita a semana 1: sono de 7 horas, dia sem álcool."), ("Corpo", "Aeróbico 40 minutos."),
              ("Plano para a parceria", "Leia o quadro \"quando houver alguém\": é o roteiro da semana 2 a dois."),
              ("Corpo", "Aeróbico 40 minutos + Kegel."), ("Balanço", "Registro final e rotina de manutenção.")]
    return s1 + s2 + s3


def _dias_libido(p: dict) -> list[tuple[str, str]]:
    dupla = p["dupla"]
    return [("Diário do desejo", "Uma vez por dia, dê nota de 0 a 10 ao seu desejo e anote o que estava acontecendo."),
            ("Sono", "Hoje a meta é 7 horas. Horário fixo para deitar, tela longe."),
            ("Acelera e freia", "Liste o que acende seu desejo (aceleradores) e o que apaga (freios): cansaço, casa bagunçada, cobrança..."),
            ("Corpo", "20 a 30 minutos de caminhada ou dança. Movimento melhora humor e circulação."),
            ("Estresse", "Respiração 4-6 duas vezes. Tire uma tarefa da sua lista ou peça ajuda com ela."),
            ("Autoconhecimento", "10 minutos de toque no próprio corpo, sem objetivo, só notando o que é bom."),
            ("Registro", "Olhe o diário: em que dias a nota subiu? O que tinha em comum?"),
            ("Contar os freios", "Mostre para quem está com você a sua lista de freios." if dupla else "Escolha os 2 maiores freios da lista."),
            ("Tirar um freio", "Resolva um freio concreto: celular fora do quarto, porta trancada, divisão de tarefa."),
            ("Desejo que vem depois", "Topar começar com carinho, sem obrigação de continuar. Combine que dá para parar a qualquer hora."),
            ("Fantasia", "Escreva, só para você, 3 coisas que gostaria de sentir ou experimentar."),
            ("Corpo e sono", "Caminhada de 30 minutos e 7 horas de sono."),
            ("Encontro marcado", "Marque dia e hora para um momento a dois. Prepare o clima antes." if dupla
             else "Marque um momento só seu, com tempo e privacidade, para se tocar sem pressa."),
            ("Registro", "Compare o diário da semana 2 com a semana 1."),
            ("Novidade", "Mude uma coisa: lugar, horário, luz, música."),
            ("Sim, não, talvez", "Façam a lista sim, não, talvez." if dupla else "Faça a sua lista sim, não, talvez: ajuda a saber o que quer."),
            ("Elogio", "Faça um elogio específico (não sobre aparência) e note como se sente ao receber um."),
            ("Toque longo", "20 minutos de toque sem objetivo." + (" Foco nas sensações, fase 1." if dupla else "")),
            ("Provocação", "Mande uma mensagem no meio do dia avisando o que quer mais tarde." if dupla
             else "Leia ou ouça algo que te provoque, sem vídeo, e deixe a imaginação trabalhar."),
            ("Encontro", "Repita o encontro marcado, agora com um item da lista."),
            ("Balanço", "Registro final: diário da semana 3, o que funcionou e o que vai manter.")]


def _dias_casal(p: dict) -> list[tuple[str, str]]:
    x = p["parceiro"] or "a pessoa que está com você"
    return [("Ritual de 6 segundos", f"Beijo de 6 segundos ao sair e ao chegar. 20 minutos de conversa sem tela com {x}."),
            ("Mapa do outro", "Perguntem um ao outro: qual a maior preocupação de hoje? Qual sonho anda parado? O que te faz sentir cuidado?"),
            ("Admiração", "Diga uma coisa específica que você admira e por quê."),
            ("Abraço longo", "Abraço de 20 segundos, duas vezes no dia. Carinho fora da cama, sem virar convite."),
            ("Encontro em casa", "1 hora sem tela: jantar, jogo ou música. Combinem que ninguém fala de conta nem de filho."),
            ("Como era no começo", "Contem um ao outro a lembrança favorita do início do namoro."),
            ("Revisão", "Cada um diz o que foi bom na semana e o que quer repetir."),
            ("Sem cobrança", "Combinem: esta semana não tem pressão por sexo. O toque fica livre."),
            ("Foco nas sensações 1", "15 minutos cada um, sem tocar seios e genitais. Quem recebe diz o que é bom."),
            ("Massagem", "Massagem com óleo, 20 minutos. Quem recebe orienta a pressão."),
            ("Conversa difícil, começo suave", "Escolham um assunto que pesa. Comece com \"eu sinto... quando... e preciso de...\"; sem \"você sempre\"."),
            ("Foco nas sensações 2", "Agora pode tocar tudo, ainda sem buscar orgasmo nem penetração."),
            ("Banho juntos", "Banho com calma, sem pressa nem objetivo."),
            ("Revisão", "O que mudou na semana? O que ficou difícil?"),
            ("Sim, não, talvez", "Cada um faz a sua lista sozinho."),
            ("Juntar as listas", "Comparem só os sim e talvez em comum. O não do outro não se discute."),
            ("Encontro fora", "Saiam de casa: um lugar novo, mesmo que simples."),
            ("Primeiro item", "Experimentem um item que os dois marcaram sim."),
            ("Carta", "Cada um escreve um bilhete: o que eu desejo em você."),
            ("Noite planejada", "Um dos dois planeja a noite inteira; o outro só aceita o convite."),
            ("Balanço e acordos", "Combinem o que fica: 1 encontro por semana, 20 minutos de conversa por dia, 1 novidade por mês.")]


def _dias_porno(p: dict) -> list[tuple[str, str]]:
    meta = "zero" if p.get("objetivo") == "parar" else "menos vezes, com escolha"
    return [("Mapa dos gatilhos", "A cada vontade, anote: hora, lugar, o que sentia (tédio, estresse, solidão, sono)."),
            ("Mudar o ambiente", "Celular fora do quarto à noite. Ative o filtro de conteúdo adulto do celular e do navegador."),
            ("Surfar a vontade", "Na primeira vontade do dia, faça os 10 minutos de surfar a vontade antes de decidir qualquer coisa."),
            ("Lista de saída", "Escreva 5 coisas de 5 minutos para trocar: banho, flexões, sair do cômodo, ligar para alguém, caminhar."),
            ("Noite", "A maioria das recaídas vem tarde da noite: horário fixo para deitar, tela fora da cama."),
            ("Corpo", "30 minutos de exercício: baixa ansiedade e melhora o sono."),
            ("Registro", "Quantas vontades, quantas vezes surfou, quantas recaídas. Sem culpa: é dado."),
            ("Se... então...", "Escreva 3 regras: \"se eu estiver sozinho na cama com o celular, então vou deixá-lo na sala\"."),
            ("Fechar portas", "Tire os apps e atalhos que levam ao conteúdo. Navegador anônimo desligado."),
            ("Gente de verdade", "Converse com alguém hoje, ao vivo ou por ligação. Solidão é gatilho forte."),
            ("Se recair", "Recaída não zera o plano. Anote o que veio antes e qual regra faltou. Volte no dia seguinte."),
            ("Corpo sem tela", "Se sentir desejo, use a imaginação e o próprio corpo, sem vídeo." if p.get("objetivo") == "parar"
             else "Escolha com antecedência quando vai ver, em vez de ceder na hora."),
            ("Corpo", "30 minutos de exercício."),
            ("Registro", "Compare a semana 2 com a semana 1."),
            ("Por quê", "Escreva os 3 motivos que fizeram você começar este plano e deixe à vista."),
            ("Conversa honesta", "Conte para quem está com você o que está fazendo, se for seguro." if p["dupla"]
             else "Conte para um amigo de confiança: ter alguém sabendo ajuda."),
            ("Plano do tédio", "Liste 3 coisas para as noites sem nada para fazer."),
            ("Plano da noite difícil", "Escreva o passo a passo para a pior hora (ex.: domingo à noite)."),
            ("Corpo", "30 minutos de exercício."),
            ("Progresso", "Conte quantos dias cumpriu a meta (" + meta + ") e o que melhorou no sono, foco ou humor."),
            ("Manutenção", "Hábito novo leva semanas para firmar: mantenha as regras e o registro até o dia 66.")]


DIAS = {"durar": _dias_durar, "erecao": _dias_erecao, "libido": _dias_libido, "casal": _dias_casal, "pornografia": _dias_porno}
EXER_PORTA = {"durar": ["respiracao", "kegel", "reverso", "escala", "paravolta", "pressao"] + ["sensacoes"],
              "erecao": ["aerobico", "kegel", "respiracao", "sensacoes"],
              "libido": ["respiracao", "sensacoes", "simnao"],
              "casal": ["conversa", "sensacoes", "simnao"],
              "pornografia": ["onda", "respiracao"]}
TITULO = {"durar": ("Mais controle", "em 21 dias"), "erecao": ("Ereção e confiança", "em 21 dias"),
          "libido": ("Desejo de volta", "em 21 dias"), "casal": ("Reacender a dois", "em 21 dias"),
          "pornografia": ("Menos tela,", "mais vida em 21 dias")}


def diagnostico(p: dict) -> list[str]:
    """Parágrafos do 'o que está acontecendo com você', a partir das respostas."""
    porta, out = p["porta"], []
    if porta == "durar":
        t = {"menos1": "menos de 1 minuto", "1a2": "de 1 a 2 minutos", "2a5": "de 2 a 5 minutos", "mais5": "mais de 5 minutos"}.get(p.get("tempo"), "")
        if t:
            out.append(f"Você contou que hoje costuma durar {t}. Ejaculação rápida é a queixa sexual mais comum entre homens, e o controle "
                       "se treina: ele depende de perceber a excitação antes do ponto sem volta e de saber relaxar o corpo nessa hora.")
        if p.get("ansiedade") in ("muito", "as_vezes"):
            out.append("A ansiedade acelera tudo: o corpo em alerta chega mais rápido ao orgasmo. Por isso o plano começa pela respiração.")
        if p.get("porno") == "diario":
            out.append("Masturbação rápida vendo vídeo todo dia ensina o corpo a terminar rápido. Nas semanas do plano, treine devagar e sem tela.")
    elif porta == "erecao":
        m = p.get("matinal")
        if m == "sim":
            out.append("Você costuma acordar com ereção. Isso sugere que vasos e nervos funcionam, e que ansiedade, cansaço ou o contexto "
                       "pesam bastante. O plano ataca as duas frentes.")
        elif m == "nao":
            out.append("Você quase não acorda com ereção: o foco do plano é o corpo primeiro, com aeróbico e assoalho desde o dia 1.")
        risco = [x for x in p["saude"] if x not in ("nenhuma", "")]
        if risco:
            nomes = {"pressao": "pressão alta", "diabetes": "diabetes", "colesterol": "colesterol alto", "peso": "sobrepeso", "humor": "ansiedade ou depressão"}
            out.append("Você marcou " + ", ".join(nomes.get(x, x) for x in risco) + ". Elas pesam na ereção; quanto mais em dia estiverem, "
                       "melhor o plano funciona.")
        if p.get("oque") == "parceria":
            out.append("Sozinho funciona e com outra pessoa falha: esse é o retrato clássico da ansiedade de desempenho, que o plano trata na semana 2.")
    elif porta == "libido":
        if p.get("oque") == "responsivo":
            out.append("Você pensa em sexo, mas na hora não engata. Para muita gente o desejo não vem antes: ele aparece depois que o toque começa. "
                       "Isso tem nome, desejo responsivo, e não é defeito.")
        if p.get("oque") == "diferente":
            out.append("Desejos diferentes no casal são a regra, não a exceção. O plano ajuda a achar o meio sem cobrança.")
        nomes = {"sono": "cansaço e sono ruim", "estresse": "estresse", "relacao": "problemas na relação", "corpo": "autoestima",
                 "remedio": "remédios", "nao_sei": "causa ainda não clara"}
        if p["causa"]:
            out.append("O que pode estar pesando, pelas suas respostas: " + ", ".join(nomes.get(x, x) for x in p["causa"]) + ". São freios do desejo; "
                       "o plano tira um por vez.")
    elif porta == "casal":
        nomes = {"rotina": "a rotina", "tempo": "a falta de tempo", "brigas": "as brigas", "diferenca": "um querer mais que o outro",
                 "carinho": "pouco carinho fora da cama", "falar": "a dificuldade de falar de sexo"}
        if p["pesa"]:
            out.append("O que mais pesa hoje: " + ", ".join(nomes.get(x, x) for x in p["pesa"]) + ". Desejo no casal costuma voltar quando volta a "
                       "conexão do dia a dia, por isso a semana 1 nem chega perto da cama.")
        if p.get("filhos") == "pequenos":
            out.append("Com filhos pequenos, o cansaço é real: os exercícios cabem em 20 minutos, de propósito.")
    elif porta == "pornografia":
        q = {"diario": "todo dia", "semana": "várias vezes por semana", "uma": "uma vez por semana", "menos": "menos que isso"}.get(p.get("freq"), "")
        if q:
            out.append(f"Você contou que vê {q}. O plano não é sobre culpa: é sobre recuperar a escolha. Força de vontade sozinha cansa; "
                       "mudar o ambiente e ter um plano para a hora da vontade funciona melhor.")
        if "desejo" in p["afeta"]:
            out.append("Você notou efeito no desejo ou na ereção com outra pessoa. Muita gente sente o desejo voltar mais forte "
                       "quando para de gastar tudo na tela.")
    out.append("Os 21 dias abaixo foram ajustados às suas respostas. Cada dia leva de 10 a 20 minutos.")
    return out


NATURAL = {
    "erecao": [("Beterraba", "um copo de suco ou uma porção assada por dia", "o nitrato dela vira óxido nítrico, que abre os vasos"),
               ("Melancia", "algumas fatias no dia", "tem citrulina, que o corpo usa para produzir óxido nítrico"),
               ("Ginseng vermelho coreano", "cápsula, na dose do rótulo", "é o natural com mais estudos para ereção"),
               ("L-citrulina ou L-arginina", "suplemento, na dose do rótulo", "ajudam a circulação; muita gente usa antes do treino"),
               ("Cacau 70% ou mais", "2 quadradinhos por dia", "flavonoides que ajudam os vasos"),
               ("Maca peruana", "1 colher de chá do pó no café, suco ou vitamina", "mais disposição e desejo")],
    "durar": [("Maca peruana", "1 colher de chá do pó por dia", "disposição sem acelerar"),
              ("Chá de camomila ou melissa", "uma xícara 1 hora antes", "acalma e tira a pressa da cabeça"),
              ("Magnésio", "alimentos: banana, castanhas, folhas verdes", "ajuda o corpo a relaxar"),
              ("Menos cafeína à noite", "nada de café ou energético 4 horas antes", "cafeína deixa o corpo mais acelerado")],
    "libido": [("Maca peruana", "1 colher de chá do pó por dia, no café ou na vitamina", "é a mais usada para o desejo; estudos pequenos mostram aumento"),
               ("Ginseng", "cápsula, na dose do rótulo", "disposição e desejo"),
               ("Zinco", "ostra, carne vermelha, semente de abóbora", "importante para os hormônios"),
               ("Sol de manhã", "15 minutos", "melhora o sono e a vitamina D"),
               ("Cacau 70% ou mais", "2 quadradinhos por dia", "humor e circulação")],
    "casal": [("Maca peruana para os dois", "1 colher de chá do pó na vitamina do café da manhã", "disposição e desejo"),
              ("Óleo de massagem", "amêndoas com algumas gotas de óleo essencial de ylang-ylang ou canela", "o cheiro marca o momento"),
              ("Cacau 70% ou mais", "dividam depois do jantar", "humor e clima"),
              ("Jantar leve", "nada de comida pesada antes da noite", "barriga cheia derruba o clima")],
    "pornografia": [("Banho frio", "na hora da vontade forte, 2 minutos", "corta o pico da vontade"),
                    ("Exercício", "flexões ou agachamentos até cansar", "gasta a energia na hora"),
                    ("Chá de camomila ou mulungu à noite", "uma xícara antes de deitar", "ajuda a dormir em vez de ficar no celular"),
                    ("Sol de manhã", "15 minutos", "regula o sono e o humor")],
}


def html_natural(p: dict) -> str:
    itens = NATURAL.get(p["porta"], [])
    if not itens:
        return ""
    linhas = "".join(f'<tr><td class="t">{e(n)}</td><td>{e(c)}</td><td>{e(w)}</td></tr>' for n, c, w in itens)
    return f'<h3>Dicas naturais de apoio</h3><table><tr><th>O quê</th><th>Como usar</th><th>Para quê</th></tr>{linhas}</table>'


def nota_final(p: dict) -> str:
    """Nota pequena no fim do PDF, sem caixa nem negrito (pedido do Lucas, 15/12)."""
    extra = (" Quem toma remédio de pressão ou do coração confirma antes os suplementos e qualquer remédio de ereção."
             if p["porta"] == "erecao" else "")
    return f'<p class="nota">Isto é uma recomendação geral. Qualquer dúvida, fale com um médico.{extra}</p>'


def parceria_quadro(p: dict) -> str:
    if p["dupla"] or p["porta"] not in ("durar", "erecao"):
        return ""
    return ('<h3>Quando houver alguém</h3><p>Conte que você está treinando, combine que não há cobrança e comece pelo foco nas sensações: '
            '15 minutos cada um, sem penetração. Depois avance como na semana 2 e 3: pausas combinadas, ritmo lento e, se a ansiedade subir, '
            'volte um passo. Quem está com você costuma ajudar muito mais quando sabe o que está acontecendo.</p>')


# ------------------------------------------------------------------------------------------------ HTML/PDF
CSS = """
@font-face{font-family:Inter;src:url('{f}/Inter.ttf')}
@page{size:A4;margin:16mm 15mm 16mm;@bottom-center{content:counter(page);font:9pt Inter;color:#8a6863}}
@page:first{margin:0;@bottom-center{content:none}}
*{box-sizing:border-box}body{font-family:Inter;color:#1c1012;font-size:10.5pt;line-height:1.5}
h1,h2,h3{margin:0;line-height:1.15}h2{font-size:20pt;font-weight:800;margin:0 0 4mm}h3{font-size:12.5pt;font-weight:700;margin:5mm 0 2mm}
.k{font-size:8.5pt;letter-spacing:2.5pt;text-transform:uppercase;color:#b0182f;font-weight:700;margin:0 0 2mm}
.capa{height:297mm;padding:26mm 20mm;background:#120709;color:#fbefe9;page-break-after:always;position:relative}
.capa .tag{display:inline-block;border:1px solid #c9a063;color:#e6c999;border-radius:99px;padding:2mm 5mm;font-size:9pt;letter-spacing:2pt;text-transform:uppercase}
.capa h1{font-size:44pt;font-weight:800;margin:22mm 0 6mm;line-height:1.04}.capa h1 span{color:#f2b8a8}
.capa .nome{font-size:20pt;font-weight:600;margin-top:12mm}.capa .sub{color:#c9a9a4;font-size:12pt;max-width:140mm}
.capa .rod{position:absolute;bottom:20mm;left:20mm;right:20mm;color:#8a6863;font-size:9pt;border-top:1px solid #3a1419;padding-top:4mm}
.sec{page-break-before:always}
.aviso{border:1px solid #f0c36a;background:#fff8e8;border-radius:3mm;padding:3mm 4mm;font-size:9pt;color:#5a4410;margin:4mm 0}
.ex{border:1px solid #f0e2df;border-radius:4mm;padding:2.2mm 4mm;margin:0 0 2mm;page-break-inside:avoid}
.ex h4{margin:0 0 1mm;font-size:11pt}.ex .m{font-size:8.5pt;color:#b0182f;font-weight:600;margin-bottom:1mm}.ex ol{margin:0;padding-left:4.5mm;font-size:8.8pt;line-height:1.38}
table{width:100%;border-collapse:collapse;margin:2mm 0 4mm;font-size:9.5pt}th{background:#1c1012;color:#fff;text-align:left;padding:2mm 2.5mm;font-weight:600}
td{border-bottom:1px solid #f0e2df;padding:2mm 2.5mm;vertical-align:top}tr:nth-child(even) td{background:#fdf8f7}
td.n{width:12mm;font-weight:800;color:#b0182f}td.c{width:9mm;text-align:center;color:#c9a9a4}td.t{width:42mm;font-weight:600}
.sem{background:#f7ebe8 !important;font-weight:700;color:#5a0d18}
.item{page-break-inside:avoid;margin:0 0 2.5mm;padding-left:9mm;text-indent:-9mm}.item b.nn{display:inline-block;width:9mm;text-indent:0;color:#b0182f}
.nota{font-size:8pt;color:#8a6863;margin-top:6mm}.chk td{padding:1.3mm 2.5mm}.lst{margin:0 0 2mm;padding-left:5mm}.lst li{margin:0 0 1mm}.ex p.tx{margin:0;font-size:9.4pt}td.c{width:12mm}.enc{page-break-inside:avoid;border:1px solid #f0e2df;border-radius:4mm;padding:3mm 4mm;margin:0 0 2.5mm}.enc h4{margin:0 0 1mm;font-size:11pt}.enc h4 b{color:#b0182f;margin-right:2mm}.enc p{margin:.6mm 0;font-size:9.3pt}.enc .fr{color:#b0182f;font-style:italic}.ass{margin-top:14mm;border-top:1px solid #1c1012;width:90mm;padding-top:1.5mm;font-size:9pt;color:#5d4a47}
"""


def _pagina(corpo: str) -> str:
    return (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>{CSS.replace("{f}", FONTES.as_uri())}</style></head>'
            f'<body>{corpo}</body></html>')


def _capa(titulo: str, destaque: str, p: dict, sub: str) -> str:
    return (f'<section class="capa"><span class="tag">VolupIA · plano pessoal</span><h1>{e(titulo)}<br><span>{e(destaque)}</span></h1>'
            f'<p class="sub">{e(sub)}</p><div class="nome">{e(p["nome"])}</div>'
            f'<div class="rod">Preparado em {dt.date.today():%d/%m/%Y} · volupia.rangeltech.net</div></section>')


def _ex(eid: str) -> str:
    nome, quando, passos = EXER[eid]
    return (f'<div class="ex"><h4>{e(nome)}</h4><div class="m">{e(quando)}</div>'
            f'<ol>{"".join(f"<li>{e(x)}</li>" for x in passos)}</ol></div>')


def html_conteudo(p: dict) -> str:
    c = CONTEUDO[p["porta"]]
    h = '<section class="sec"><p class="k">Entenda</p><h2>Como funciona</h2>'
    h += "".join(f"<h3>{e(t)}</h3><p>{e(x)}</p>" for t, x in c["como"])
    h += '<h3>Sinais de que está funcionando</h3><ul class="lst">' + "".join(f"<li>{e(x)}</li>" for x in c["sinais"]) + "</ul>"
    h += ('<h3>Erros que travam o resultado</h3><table><tr><th>Erro</th><th>Por que atrapalha</th><th>Faça assim</th></tr>'
          + "".join(f'<tr><td class="t">{e(a)}</td><td>{e(b)}</td><td>{e(d)}</td></tr>' for a, b, d in c["erros"]) + "</table></section>")
    h += ('<section class="sec"><p class="k">Na prática</p><h2>Técnicas que fazem diferença</h2>'
          + "".join(f'<div class="ex"><h4>{e(t)}</h4><p class="tx">{e(x)}</p></div>' for t, x in c["tecnicas"]))
    if c.get("posicoes") and (p["dupla"] or p["porta"] == "casal"):
        h += ('<h3>Posições</h3><table><tr><th>Posição</th><th>Como</th><th>Por que ajuda</th></tr>'
              + "".join(f'<tr><td class="t">{e(a)}</td><td>{e(b)}</td><td>{e(d)}</td></tr>' for a, b, d in c["posicoes"]) + "</table>")
    h += '</section>'
    if c.get("simnao"):
        h += ('<section class="sec"><p class="k">Para preencher</p><h2>Lista sim, não, talvez</h2><p>Cada um marca a sua, sem mostrar. '
              'Depois juntem só os sim e talvez em comum.</p><table class="chk"><tr><th>Ideia</th><th>Sim</th><th>Não</th><th>Talvez</th></tr>'
              + "".join(f'<tr><td>{e(x)}</td><td class="c">○</td><td class="c">○</td><td class="c">○</td></tr>' for x in c["simnao"])
              + "</table></section>")
    h += ('<section class="sec"><p class="k">Pronto para usar</p><h2>O que falar</h2>'
          + "".join(f'<div class="ex"><h4>{e(t)}</h4><p class="tx">{e(x)}</p></div>' for t, x in c["roteiro"])
          + '<h3>Se der errado</h3><table><tr><th>Aconteceu</th><th>Faça isso</th></tr>'
          + "".join(f'<tr><td class="t">{e(a)}</td><td>{e(b)}</td></tr>' for a, b in c["errado"]) + "</table></section>")
    return h


SEMANAS = {"durar": ("Conhecer o corpo", "Controle", "Levar para a vida real"), "erecao": ("Corpo primeiro", "Tirar a pressão", "Voltar com calma"),
           "libido": ("Entender o seu desejo", "Tirar os freios", "Alimentar o desejo"), "casal": ("Reconectar", "Toque sem pressão", "Desejo"),
           "pornografia": ("Entender os gatilhos", "Rotina nova", "Manter")}


def html_plano(p: dict) -> str:
    porta = p["porta"]
    t1, t2 = TITULO[porta]
    dias = DIAS[porta](p)
    exs = [x for x in EXER_PORTA[porta] if not (x == "sensacoes" and porta == "durar" and not p["dupla"])]
    if porta in ("libido",) and not p["dupla"]:
        exs = [x for x in exs if x != "sensacoes"]
    linhas = ""
    for i, (tit, txt) in enumerate(dias):
        if i % 7 == 0:
            linhas += f'<tr><td class="sem" colspan="4">Semana {i // 7 + 1} · {e(SEMANAS[porta][i // 7])}</td></tr>'
        linhas += f'<tr><td class="n">{i + 1}</td><td class="t">{e(tit)}</td><td>{e(txt)}</td><td class="c">○</td></tr>'
    diag = "".join(f"<p>{e(x)}</p>" for x in diagnostico(p))
    reg = {"durar": ("Tempo entre 5 e 7 (min)", "Treinos na semana", "Confiança (0 a 10)"),
           "erecao": ("Manhãs com ereção", "Treinos aeróbicos", "Confiança (0 a 10)"),
           "libido": ("Média do diário (0 a 10)", "Noites com 7 h de sono", "Momentos de toque"),
           "casal": ("Conversas de 20 min", "Encontros", "Conexão (0 a 10)"),
           "pornografia": ("Vontades", "Vezes que surfou", "Recaídas")}[porta]
    registro = (f'<table><tr><th></th><th>{e(reg[0])}</th><th>{e(reg[1])}</th><th>{e(reg[2])}</th></tr>'
                + "".join(f"<tr><td>Semana {s}</td><td></td><td></td><td></td></tr>" for s in (1, 2, 3)) + "</table>")
    manut = {"durar": "Kegel 3 vezes por semana e um treino de para-e-volta por semana.",
             "erecao": "Aeróbico 4 vezes por semana, Kegel diário, sono de 7 horas e a beterraba no cardápio.",
             "libido": "Diário do desejo 1 vez por semana, um encontro marcado e uma novidade por mês.",
             "casal": "Ritual de 6 segundos, 20 minutos de conversa por dia e um encontro por semana.",
             "pornografia": "Regras \"se... então...\" e registro até o dia 66; celular fora do quarto para sempre."}[porta]
    return _pagina(_capa(t1, t2, p, "Plano de 21 dias montado com as suas respostas, de 10 a 20 minutos por dia.")
                   + f'<section><p class="k">Para você</p><h2>{e(p["primeiro"])}, o que está acontecendo</h2>{diag}'
                   '<h3>Como usar</h3><p>Faça um dia de cada vez, na ordem. Perdeu um dia? Continue de onde parou, sem recomeçar. '
                   'Marque o círculo de cada dia feito e preencha o registro no fim de cada semana.</p>' + html_natural(p) + '</section>'
                   '<section class="sec"><p class="k">Ferramentas</p><h2>Os exercícios do plano</h2>'
                   + "".join(_ex(x) for x in exs) + parceria_quadro(p) + '</section>' + html_conteudo(p)
                   + f'<section class="sec"><p class="k">Dia a dia</p><h2>Os seus 21 dias</h2><table>{linhas}</table></section>'
                   f'<section class="sec"><p class="k">Registro</p><h2>Como você está indo</h2>{registro}'
                   f'<h3>Depois do dia 21</h3><p>{e(manut)}</p>{nota_final(p)}'
                   f'<div class="ass">{e(p["nome"])} · início em ___/___/______</div></section>')


def html_guia(p: dict) -> str:
    blocos, grupo = "", ""
    for n, (g, tit, prep, como, frase) in enumerate(ENCONTROS30, 1):
        if g != grupo:
            grupo = g
            blocos += f'<h3>{e(g)}</h3>'
        blocos += (f'<div class="enc"><h4><b>{n}</b>{e(tit)}</h4><p><b>Prepare:</b> {e(prep)}</p><p><b>Como:</b> {e(como)}</p>'
                   f'<p class="fr">Para começar: {e(frase)}</p></div>')
    return _pagina(_capa("Guia do casal", "30 encontros", p, "Conversa, toque e aventura: o que preparar, como fazer e a frase para começar.")
                   + '<section><p class="k">Antes de começar</p><h2>Como usar o guia</h2>'
                   '<p>Um encontro por semana já muda o clima da casa; dois por semana, muda a relação. Escolham juntos e vale vetar qualquer '
                   'ideia sem explicar. Comecem pela conversa se faz tempo que vocês não têm um momento a dois; vão para o toque quando a '
                   'conversa estiver fluindo; deixem a aventura para quando der vontade de surpreender.</p>'
                   + blocos + f'<div class="ass">{e(p["nome"])} · nosso primeiro encontro do guia: ___/___</div></section>')


def pdf(html_txt: str) -> bytes:
    from weasyprint import HTML  # importa só aqui: os testes que não geram PDF rodam sem a biblioteca
    return HTML(string=html_txt, base_url=str(RAIZ)).write_pdf()


def slug(nome: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", nome.split()[0]).strip("_") or "voce"
