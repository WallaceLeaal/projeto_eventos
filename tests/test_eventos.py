"""Execute com python -m pytest. Cada teste usa um banco vazio em memória."""
import pytest
from flask import Flask
from extensions import db
from controllers.evento_controller import evento_bp

URL = "/api/eventos"
EVENTO = {"nome": "Oficina", "data": "2027-03-12", "local": "Sala 2", "vagas": 20}


@pytest.fixture
def client():
    app = Flask(__name__)
    app.config.update(TESTING=True, SQLALCHEMY_DATABASE_URI="sqlite://")
    db.init_app(app)
    app.register_blueprint(evento_bp)
    with app.app_context():
        db.create_all()
    yield app.test_client()
    with app.app_context():
        db.session.remove()
        db.engine.dispose()


def test_cadastro_persistido(client):
    assert client.get(URL).get_json() == []
    resposta = client.post(URL, json=EVENTO)
    assert resposta.status_code == 201
    salvo = resposta.get_json()
    assert salvo["id"] > 0
    assert salvo == dict(EVENTO, id=salvo["id"])
    assert client.get(URL).get_json() == [salvo]


@pytest.mark.parametrize("dados", [
    [], {}, {"nome": "Oficina"}, {"data": "2027-03-12"},
    dict(EVENTO, vagas=-1), dict(EVENTO, vagas="abc"),
])
def test_rejeicao_sem_gravar(client, dados):
    resposta = client.post(URL, json=dados)
    assert resposta.status_code == 400
    assert resposta.get_json()["erro"]
    assert client.get(URL).get_json() == []


def test_edicao_e_exclusao(client):
    codigo = client.post(URL, json=EVENTO).get_json()["id"]
    alterado = dict(EVENTO, nome="Palestra", vagas=0)
    assert client.post(f"/editar/{codigo}", data=alterado).status_code == 302
    assert client.get(URL).get_json() == [dict(alterado, id=codigo)]
    assert client.get(f"/excluir/{codigo}").status_code == 302
    assert client.get(URL).get_json() == []
    assert client.get(f"/editar/{codigo}").status_code == 404
