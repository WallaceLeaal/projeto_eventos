# Gestão de eventos acadêmicos

**Python · Flask · Flask-SQLAlchemy · SQLite**  
Desenvolvimento Web II · DSM · Fatec Porto Ferreira  
Wallace Petterson Leal Chaves · Professor Vagner dos Santos

A aplicação permite cadastrar, listar, editar e excluir eventos pela interface web. A API também oferece consulta e cadastro em JSON.

## Capturas da aplicação

[Computador · 1100 px](docs/tela-1100.svg) · [Celular · 390 px](docs/tela-390.svg)

<img src="docs/tela-1100.svg" width="68%" alt="Tela no computador"> <img src="docs/tela-390.svg" width="25%" alt="Tela no celular">

## Fluxo e banco de dados

```mermaid
flowchart TD
 A[Formulário] --> B[Blueprint Flask]
 C[API JSON] --> B
 B --> D[EventoDAO]
 D --> E[SQLAlchemy e SQLite]
```

```mermaid
erDiagram
 PARTICIPANTE ||--o{ INSCRICAO : realiza
 EVENTO ||--o{ INSCRICAO : recebe
 PARTICIPANTE {
 int id PK
 string nome
 string email
 }
 INSCRICAO {
 int id PK
 int participante_id FK
 int evento_id FK
 string data_inscricao
 }
 EVENTO {
 int id PK
 string nome
 string data
 string local
 int vagas
 }
```

## Testes automatizados

Após instalar as dependências, execute na raiz do projeto.

```powershell
.\.venv\Scripts\python.exe -m pip install pytest
.\.venv\Scripts\python.exe -m pytest -q tests/test_eventos.py
```

Os [testes](tests/test_eventos.py) usam SQLite em memória e exercitam o Blueprint real. [Ver execuções no GitHub Actions](https://github.com/WallaceLeaal/projeto_eventos/actions/workflows/verificar.yml).

**Uso local.** A exclusão atual usa GET. Antes de abrir a aplicação ao público, migre a exclusão para POST com proteção CSRF, restrinja alterações a usuários autorizados e desative o modo de depuração.

## Executar no Windows

Com Python 3 e Git instalados, abra o PowerShell.

```powershell
git clone https://github.com/WallaceLeaal/projeto_eventos.git
cd projeto_eventos
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

No Linux e macOS, use `python3 -m venv .venv` e substitua o caminho do executável por `.venv/bin/python`.

Abra [a aplicação local](http://127.0.0.1:5000/). O Flask cria o banco em `instance/eventos.db` na primeira execução. O servidor inicia em modo de depuração para desenvolvimento local.

## Experimentar a API

Em outra janela do PowerShell, crie um evento de exemplo e consulte a lista. Cada execução do POST grava um novo registro.

```powershell
$url = 'http://127.0.0.1:5000/api/eventos'
$evento = @{
    nome = 'Oficina de Python'
    data = '2027-03-12'
    local = 'Laboratorio 1'
    vagas = 20
} | ConvertTo-Json

Invoke-RestMethod -Uri $url -Method Post -ContentType 'application/json' -Body $evento
Invoke-RestMethod -Uri $url -Method Get
```

| Requisição | Resultado esperado |
| --- | --- |
| GET /api/eventos | 200 e uma lista em JSON |
| POST /api/eventos com nome e data | 201 e o evento com seu ID |
| POST sem nome ou data, ou com vagas negativas | 400 e uma mensagem no campo `erro` |

O campo `data` é armazenado como texto. Use o formato AAAA-MM-DD para manter os registros consistentes. Local e vagas são opcionais.

## Organização do código

[app.py](app.py) inicializa o banco e registra o Blueprint. O [controlador](controllers/evento_controller.py) recebe as requisições e delega o acesso aos dados ao EventoDAO. O [modelo Evento](models/evento.py) mapeia a tabela e define os campos devolvidos pela API.

O projeto também inclui modelos de participante e inscrição. A API descrita aqui cobre apenas eventos.
