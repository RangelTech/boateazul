"""Funil da VolupIA (spec 105/106): quiz, prévia, regra +18 e PDF de cada porta."""
import json
import os
from pathlib import Path

os.environ["BOATE_SEM_APP"] = "1"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import funil_volupia, plano21  # noqa: E402
from app.config import Config  # noqa: E402
from app.main import criar_app  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
BASE = {"maior": "sim", "nome": "rafael souza", "idade": "31", "relacao": "namoro"}
RESP = {"durar": dict(BASE, tempo="1a2", desde="sempre", ansiedade="muito", porno="diario", exercicio="pouco"),
        "erecao": dict(BASE, oque="parceria", matinal="sim", desde="recente", saude=["pressao"], fumo="sim", alcool="fds", exercicio="nunca"),
        "libido": dict(BASE, sexo="f", oque="responsivo", causa=["sono", "remedio"], sono="pouco"),
        "casal": dict(BASE, sexo="f", tempo_junto="5a10", filhos="pequenos", pesa=["rotina", "falar"], parceiro="Camila"),
        "pornografia": dict(BASE, sexo="m", relacao="solteiro", freq="diario", quando=["noite"], objetivo="parar", afeta=["desejo"])}


@pytest.fixture
def c(tmp_path):
    return TestClient(criar_app(Config(dados=str(tmp_path), segredo_sessao="s", dev=True)))


def _lead(porta, r):
    return {"id": "x", "porta": porta, "respostas": r, "dados": {"nome": r["nome"]}}


@pytest.mark.parametrize("porta", list(RESP))
def test_pagina_quiz_e_previa(c, porta):
    assert c.get(f"/q/{porta}").status_code == 200
    q = c.get(f"/api/funil/quiz/{porta}").json()
    ids = [p["id"] for p in q["passos"]]
    assert ids[0] == "maior" and "contato" in ids
    pv = funil_volupia.previa(_lead(porta, RESP[porta]))
    assert pv["titulo"].startswith("Rafael") and len(pv["bloqueado"]) == 4 and pv["texto"].strip()


@pytest.mark.parametrize("r", [dict(RESP["durar"], maior=""), dict(RESP["durar"], idade="17")])
def test_menor_ou_sem_confirmar_barra(r):
    with pytest.raises(Exception) as x:
        funil_volupia.previa(_lead("durar", r))
    assert "18" in str(x.value)


def test_quizzes_validos_e_respostas_existem():
    for porta, r in RESP.items():
        q = json.loads((RAIZ / "quizzes" / f"{porta}.json").read_text(encoding="utf-8"))
        passos = {p["id"]: p for p in q["passos"]}
        for k, v in r.items():
            if k in passos and passos[k].get("opcoes"):
                validos = {o["v"] for o in passos[k]["opcoes"]}
                for x in (v if isinstance(v, list) else [v]):
                    assert x in validos, (porta, k, x)


def test_combos_e_ofertas():
    ofs, combos = funil_volupia.carregar(RAIZ / "funil_ofertas.json")
    for porta in plano21.PORTAS:
        assert set(ofs[porta]) == {"principal", "guia", "zap"} and combos[porta]["guia"]
        assert combos[porta]["zap"] and combos[porta]["guia+zap"]


def test_conselheira_zap_desligada_sem_flag(tmp_path, monkeypatch):
    from fastapi import FastAPI
    monkeypatch.delenv("VOLUPIA_CLUBE_ZAP", raising=False)
    cfg = type("C", (), {"dados": str(tmp_path), "base_url": "https://volupia.rangeltech.net"})()
    app = FastAPI()
    f = funil_volupia.montar(app, cfg)
    assert all("zap" not in it for it in f.ofertas.values())
    assert not app.state.ia_zap.ligado and app.state.ia_zap.gw.conta == 7200004
    assert "explícita" in funil_volupia.prompt_conselheira({"porta": "casal", "respostas": {}})


def test_21_dias_e_versao_solo():
    for porta, r in RESP.items():
        p = plano21.pessoa(_lead(porta, r))
        assert len(plano21.DIAS[porta](p)) == 21
    solo = plano21.pessoa(_lead("durar", dict(RESP["durar"], relacao="solteiro")))
    assert "Quando houver alguém" in plano21.html_plano(solo)


def test_sem_remedio_nem_dose():
    for porta, r in RESP.items():
        h = plano21.html_plano(plano21.pessoa(_lead(porta, r))).lower()
        for proibido in ("sildenafila", "tadalafila", " mg", "dapoxetina", "aumentar o pênis", "garantido"):
            assert proibido not in h, (porta, proibido)


@pytest.mark.parametrize("porta", list(RESP))
def test_pdf_gera(porta):
    pytest.importorskip("weasyprint")
    arqs = funil_volupia.gerar(_lead(porta, RESP[porta]), ["guia"])
    assert [a[0] for a in arqs] == ["Plano_21_dias_Rafael.pdf", "Guia_30_encontros_Rafael.pdf"]
    assert all(a[1][:4] == b"%PDF" for a in arqs)
