"""
Testes automatizados do TechVagas.  Rodar com:  python -m pytest -q
(usam banco SQLite em memória e CSRF desligado — veja TestConfig em config.py)
"""
import pytest

from config import TestConfig
from techvagas import create_app
from techvagas.extensions import db
from techvagas.models import Candidatura, Empresa, InscricaoNewsletter, MensagemContato, Vaga


@pytest.fixture
def app():
    app = create_app(TestConfig)
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def login(client):
    return client.post("/painel/login", data={"senha": TestConfig.ADMIN_PASSWORD}, follow_redirects=True)


def test_seed_e_paginas_publicas(client, app):
    with app.app_context():
        assert Empresa.query.count() == 5
        assert Vaga.query.count() == 12
    for url in ["/", "/vagas", "/vagas/BKD-027", "/empresas", "/empresas/orbita",
                "/contato", "/favoritos", "/painel/login"]:
        assert client.get(url).status_code == 200, url
    assert client.get("/vagas/XXX-000").status_code == 404
    assert client.get("/empresas/nao-existe").status_code == 404


def test_filtros_vagas(client):
    html = client.get("/vagas?area=backend").get_data(as_text=True)
    assert "BKD-027" in html and "BKD-061" in html and "FRT-052" not in html
    html = client.get("/vagas?senioridade=Estágio&modalidade=Remoto").get_data(as_text=True)
    assert "REM-014" in html and "DEV-041" not in html
    html = client.get("/vagas?q=kubernetes").get_data(as_text=True)
    assert "DEV-091" in html and "1 vaga encontrada" in html
    html = client.get("/vagas?q=Praia Tech").get_data(as_text=True)
    assert "MOB-009" in html and "UXI-018" in html


def test_candidatura(client, app):
    dados = {"nome": "Maria Silva", "email": "maria@exemplo.com", "aceite": "y"}
    r = client.post("/vagas/BKD-027", data=dados, follow_redirects=True)
    assert "Candidatura enviada" in r.get_data(as_text=True)
    r = client.post("/vagas/BKD-027", data=dados, follow_redirects=True)
    assert "já se candidatou" in r.get_data(as_text=True)
    r = client.post("/vagas/BKD-027", data={"nome": "A", "email": "x"})
    assert "Informe um e-mail válido" in r.get_data(as_text=True)
    with app.app_context():
        assert Candidatura.query.count() == 1


def test_contato_e_newsletter(client, app):
    r = client.post("/contato", data={
        "nome": "João Souza", "email": "joao@exemplo.com", "assunto": "Sugestão para o site",
        "mensagem": "Gostaria de sugerir um filtro por salário.", "privacidade": "y",
    }, follow_redirects=True)
    assert "Mensagem enviada" in r.get_data(as_text=True)
    r = client.post("/contato", data={"nome": "Jo"})
    assert "Selecione um assunto" in r.get_data(as_text=True)

    client.post("/newsletter", data={"nl-email": "ana@exemplo.com"})
    r = client.post("/newsletter", data={"nl-email": "ana@exemplo.com"}, follow_redirects=True)
    assert "já está inscrito" in r.get_data(as_text=True)
    with app.app_context():
        assert MensagemContato.query.count() == 1
        assert InscricaoNewsletter.query.count() == 1


def test_favoritos(client):
    r = client.post("/vagas/DAT-070/favoritar", headers={"Accept": "application/json"})
    assert r.get_json() == {"favorito": True, "total": 1, "mensagem": "Vaga salva nos favoritos."}
    assert "DAT-070" in client.get("/favoritos").get_data(as_text=True)
    r = client.post("/vagas/DAT-070/favoritar", headers={"Accept": "application/json"})
    assert r.get_json()["favorito"] is False


def test_painel_protegido_e_crud(client, app):
    assert client.get("/painel/").status_code == 302
    assert "Senha incorreta" in client.post("/painel/login", data={"senha": "errada"},
                                            follow_redirects=True).get_data(as_text=True)
    assert "Painel administrativo" in login(client).get_data(as_text=True)

    r = client.post("/painel/empresas/nova", data={
        "nome": "Café & Código", "segmento": "Software house", "cidade": "Santo André, SP",
        "descricao": "Pequena software house especializada em sistemas web sob medida.",
    }, follow_redirects=True)
    assert r.status_code == 200
    with app.app_context():
        empresa = Empresa.query.filter_by(nome="Café & Código").one()
        assert empresa.slug == "cafe-codigo"
        empresa_id = empresa.id

    r = client.post("/painel/vagas/nova", data={
        "titulo": "Estagiário(a) Python/Flask", "empresa_id": empresa_id, "area": "backend",
        "tipo": "Estágio", "senioridade": "Estágio", "modalidade": "Híbrido",
        "local": "Santo André, SP", "salario": "R$ 1.900", "tags": "Python, Flask , SQL",
        "descricao": "Apoio no desenvolvimento de APIs e páginas com Flask.",
        "requisitos": "Cursando TI\nNoções de Python", "ativa": "y",
    }, follow_redirects=True)
    html = r.get_data(as_text=True)
    assert "BKD-100" in html and "Estagiário(a) Python/Flask" in html
    with app.app_context():
        vaga = Vaga.query.filter_by(codigo="BKD-100").one()
        assert vaga.tags == ["Python", "Flask", "SQL"]
        assert vaga.requisitos == ["Cursando TI", "Noções de Python"]
        vaga_id = vaga.id

    client.post(f"/painel/vagas/{vaga_id}/alternar")
    assert "/vagas/BKD-100\"" not in client.get("/vagas").get_data(as_text=True)

    client.post("/vagas/DAT-033", data={"nome": "Lia", "email": "lia@ex.com", "aceite": "y"})
    with app.app_context():
        cid = Candidatura.query.one().id
    client.post(f"/painel/candidaturas/{cid}/status", data={"status": "Em análise"})
    with app.app_context():
        assert db.session.get(Candidatura, cid).status == "Em análise"

    for url in ["/painel/candidaturas", "/painel/mensagens", f"/painel/vagas/{vaga_id}/editar",
                f"/painel/empresas/{empresa_id}/editar"]:
        assert client.get(url).status_code == 200, url

    client.post(f"/painel/vagas/{vaga_id}/excluir")
    with app.app_context():
        assert Vaga.query.filter_by(codigo="BKD-100").first() is None
