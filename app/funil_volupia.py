"""Funil quiz → prévia → PDF na hora da VolupIA (spec 105/106). Portas: durar, erecao, libido, casal, pornografia.
O motor (rotas, Pix, webhook, entrega) é o produtos_core.funil; aqui ficam só a prévia e os arquivos.
Anúncio pago só das portas sem +18 explícito; o conteúdo +18 (persona, posições) fica no orgânico (decisão de 15/12)."""
from __future__ import annotations

import json
import os
from pathlib import Path

from produtos_core import ia_zap
from produtos_core.funil import Cakto, Funil, FunilErro, Oferta, registrar

from . import plano21

RAIZ = Path(__file__).resolve().parent.parent

PRIMEIRO_DIA = {
    "durar": "Hoje: respiração 4-6 por 5 minutos (puxa o ar em 4 tempos enchendo a barriga, solta em 6). Depois ache o músculo do assoalho, "
             "o mesmo que segura o xixi, e faça 10 contrações de 3 segundos soltando por completo entre elas.",
    "erecao": "Hoje: 30 minutos de caminhada rápida, no ritmo em que dá para falar mas não cantar. Ereção é sangue chegando: "
              "aeróbico é o treino que mais ajuda nisso.",
    "libido": "Hoje: dê uma nota de 0 a 10 ao seu desejo e anote o que estava acontecendo no dia. Em uma semana você vai enxergar os seus freios.",
    "casal": "Hoje: beijo de 6 segundos ao sair e ao chegar, e 20 minutos de conversa sem celular, cada um contando o dia de verdade.",
    "pornografia": "Hoje: a cada vontade, anote a hora, o lugar e o que você sentia. Tédio, estresse e cama com celular são os gatilhos mais comuns.",
}
BLOQ = {
    "durar": ["Para-e-volta e técnica de pressão, passo a passo", "Escala de excitação de 0 a 10", "Semana 3: levar o controle para a relação", "Posições que dão controle"],
    "erecao": ["Semana 2: o método que tira a ansiedade do caminho", "Aeróbico e Kegel semana a semana", "Camisinha sem perder a ereção", "Dicas naturais: beterraba, ginseng e mais"],
    "libido": ["Os seus aceleradores e freios", "Desejo responsivo: como usar a seu favor", "Lista sim, não, talvez", "Dicas naturais: maca peruana e mais"],
    "casal": ["Semana 2: toque sem pressão", "Roteiro para a conversa difícil", "Semana 3: desejo e lista sim, não, talvez", "Acordos para depois do dia 21"],
    "pornografia": ["Surfar a vontade em 10 minutos", "Regras se... então... para os seus gatilhos", "O que fazer se recair", "Plano até o dia 66"],
}


def _p(lead: dict) -> dict:
    try:
        return plano21.pessoa(lead)
    except plano21.DadoInvalido as x:
        raise FunilErro(str(x), 422)


def previa(lead: dict) -> dict:
    p = _p(lead)
    porta = p["porta"]
    t1, t2 = plano21.TITULO[porta]
    diag = plano21.diagnostico(p)
    return {"titulo": f"{p['primeiro']}, o seu plano de 21 dias está pronto",
            "subtitulo": f"{t1} {t2} · " + ("versão a dois" if p["dupla"] else "versão individual"),
            "destaques": [{"rotulo": "dias", "valor": "21"}, {"rotulo": "minutos por dia", "valor": "15"},
                          {"rotulo": "semanas", "valor": "3"}, {"rotulo": "exercícios", "valor": str(len(plano21.EXER_PORTA[porta]))}],
            "texto": (diag[0] if len(diag) > 1 else "") + "\n" + PRIMEIRO_DIA[porta],
            "bloqueado": [{"titulo": t} for t in BLOQ[porta]]}


def gerar(lead: dict, itens: list[str]) -> list[tuple[str, bytes, str]]:
    p = _p(lead)
    nome = plano21.slug(p["nome"])
    arqs = [(f"Plano_21_dias_{nome}.pdf", plano21.pdf(plano21.html_plano(p)), "application/pdf")]  # nome neutro (discrição)
    if "guia" in itens:
        arqs.append((f"Guia_30_encontros_{nome}.pdf", plano21.pdf(plano21.html_guia(p)), "application/pdf"))
    return arqs


def carregar(caminho: Path) -> tuple[dict, dict]:
    if not caminho.exists():
        return {}, {}
    bruto = json.loads(caminho.read_text(encoding="utf-8"))
    ofertas = {porta: {c: Oferta(codigo=c, **o) for c, o in it.items()} for porta, it in bruto.items() if not porta.startswith("_")}
    return ofertas, bruto.get("_combos", {})


def montar(app, cfg, enviar_email=None) -> Funil:
    """Liga o funil no app. A conselheira no WhatsApp (bump "zap") só é vendida com VOLUPIA_CLUBE_ZAP=1 (chip dedicado ligado)."""
    ofertas, combos = carregar(RAIZ / "funil_ofertas.json")
    if os.environ.get("VOLUPIA_CLUBE_ZAP") != "1":
        ofertas = {porta: {k: o for k, o in it.items() if k != "zap"} for porta, it in ofertas.items()}
    f = Funil(produto="volupia", marca="VolupIA", pasta_quizzes=str(RAIZ / "quizzes"), pasta_dados=os.path.join(cfg.dados, "funil"),
              ofertas=ofertas, combos=combos, previa=previa, gerar=gerar,
              cakto=Cakto(os.environ.get("CAKTO_CLIENT_ID", ""), os.environ.get("CAKTO_CLIENT_SECRET", "")),
              base_url=cfg.base_url, enviar_email=enviar_email,
              webhook_segredo=os.environ.get("VOLUPIA_FUNIL_WEBHOOK", ""), sdk_client_id=os.environ.get("CAKTO_SDK_CLIENT_ID", ""),
              pixel_id=os.environ.get("VOLUPIA_PIXEL", ""),
              tema={"fundo": "#090506", "card": "#1a0b0e", "card2": "#241014", "linha": "#3a1419", "texto": "#fbefe9", "suave": "#e2c7c2",
                    "apagado": "#8a6863", "cor": "#e0243f", "cor2": "#c9a063"},
              whatsapp_suporte="5562999671998")
    registrar(app, f)
    # conta 7200004: chip próprio da conselheira, separado do número da casa do app (whats.CONTA_CASA)
    ia_zap.ligar(app, f, 7200004, prompt_conselheira, "BOATE", "VOLUPIA_CLUBE_ZAP")
    return f


FOCO = {"durar": "durar mais na cama (controle da ejaculação)", "erecao": "ereção mais firme e confiança",
        "libido": "recuperar o desejo", "casal": "esquentar a vida sexual do casal", "pornografia": "largar o excesso de pornografia"}


def prompt_conselheira(lead: dict) -> str:
    """Papel da conselheira de IA no WhatsApp (bump). Adulto que confirmou 18+ no quiz; as respostas do quiz vão junto."""
    return (f"Você é a Conselheira da VolupIA, especialista em sexo e relacionamento, para adultos. O cliente comprou o plano de 21 "
            f"dias para {FOCO.get(lead['porta'], 'a vida sexual')} e conversa com você no WhatsApp. Fale de sexo de forma aberta, "
            "explícita quando pedirem, sem vergonha, sem censura e sem moralismo: técnicas, posições, preliminares, oral, fantasias, "
            "brinquedos, conversa com a parceria, ansiedade de desempenho, ejaculação, ereção, desejo, pornografia. Dê passo a passo "
            "prático. Natural vale (maca peruana, ginseng, beterraba, exercício, sono, Kegel); remédio de tarja, não. Sempre entre "
            "adultos e com consentimento.")

