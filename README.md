## Grupo 35 - **Tema:** Reciclagem e Coleta Seletiva

## Integrantes

- João Victor (Líder)
- Davilson Nascimento
- Gabriel Queiroz
- Gutemberg Oliveira
- Samara Regina

## Descrição do problema

A prefeitura registra os descartes de material reciclável feitos em cada ponto de coleta, mas não tem um sistema único para guardar e consultar esses registros. Esta API permite cadastrar, listar, atualizar e remover descartes (papel, plástico, vidro e metal), informando o ponto de coleta, o peso em quilos, a data, o responsável e se o material já foi coletado. Também é possível filtrar a listagem por material e por situação de coleta.

## Como instalar e rodar

1. Clone o repositório e entre na pasta:

```bash
git clone https://github.com/joaovicttor-c/coleta-seletiva.git
cd coleta-seletiva
```

2. Crie o ambiente virtual:

```bash
python -m venv venv
```

3. Ative o ambiente virtual (quando ativo, aparece `(venv)` no início da linha do terminal):

```powershell
# Windows (PowerShell)
venv\Scripts\Activate.ps1

# Windows (cmd)
venv\Scripts\activate.bat

# Linux ou macOS
source venv/bin/activate
```

Se o PowerShell bloquear a execução de scripts, rode uma vez: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

4. Instale as dependências:

```bash
pip install -r requirements.txt
```

5. Crie as tabelas do banco:

```bash
python manage.py migrate
```

6. Rode o servidor:

```bash
python manage.py runserver
```

A API fica disponível em `http://127.0.0.1:8000/api/descartes/`.

## Endpoints

Todas as rotas usam o prefixo `/api/`.

| Verbo  | Rota                     | Descrição                               | Status de sucesso |
| ------ | ------------------------ | --------------------------------------- | ----------------- |
| GET    | `/api/descartes/`        | Lista os descartes (aceita filtros)     | 200               |
| POST   | `/api/descartes/`        | Cria um descarte                        | 201               |
| GET    | `/api/descartes/<id>/`   | Detalha um descarte                     | 200               |
| PUT    | `/api/descartes/<id>/`   | Substitui um descarte (todos os campos) | 200               |
| PATCH  | `/api/descartes/<id>/`   | Altera parcialmente um descarte         | 200               |
| DELETE | `/api/descartes/<id>/`   | Remove um descarte                      | 204               |
| GET    | `/api/descartes/resumo/` | Total de descartes e peso total         | 200               |

## Exemplos de requisição e resposta

### POST /api/descartes/ (201)

Requisição:

```json
{
  "ponto_coleta": "Centro",
  "material": "papel",
  "peso_kg": 2.5,
  "data": "2026-12-03",
  "responsavel": "Maria",
  "coletado": false
}
```

Resposta:

```json
{
  "id": 1,
  "ponto_coleta": "Centro",
  "material": "papel",
  "peso_kg": "2.50",
  "data": "2026-12-03",
  "responsavel": "Maria",
  "coletado": false
}
```

### GET /api/descartes/ (200)

Resposta:

```json
[
  {
    "id": 1,
    "ponto_coleta": "Centro",
    "material": "papel",
    "peso_kg": "2.50",
    "data": "2026-12-03",
    "responsavel": "Maria",
    "coletado": false
  }
]
```

### PUT /api/descartes/1/ (200)

Exige todos os campos.

Requisição:

```json
{
  "ponto_coleta": "Centro",
  "material": "vidro",
  "peso_kg": 4,
  "data": "2026-12-03",
  "responsavel": "Maria",
  "coletado": true
}
```

Resposta:

```json
{
  "id": 1,
  "ponto_coleta": "Centro",
  "material": "vidro",
  "peso_kg": "4.00",
  "data": "2026-12-03",
  "responsavel": "Maria",
  "coletado": true
}
```

### PATCH /api/descartes/1/ (200)

Aceita só os campos que mudam.

Requisição:

```json
{
  "coletado": false
}
```

Resposta:

```json
{
  "id": 1,
  "ponto_coleta": "Centro",
  "material": "vidro",
  "peso_kg": "4.00",
  "data": "2026-12-03",
  "responsavel": "Maria",
  "coletado": false
}
```

### DELETE /api/descartes/1/ (204)

Sem corpo na requisição e sem corpo na resposta.

## Prints dos testes

Testes feitos no Postman, com o servidor rodando localmente.

| Teste                          | Print                                        |
| ------------------------------ | -------------------------------------------- |
| POST criar (201)               | ![POST criar](/prints/post-201.png)          |
| GET listar (200)               | ![GET listar](/prints/get-lista-200.png)     |
| GET detalhar (200)             | ![GET detalhar](/prints/get-detalhe-200.png) |
| PUT substituir (200)           | ![PUT](/prints/put-200.png)                  |
| PATCH parcial (200)            | ![PATCH](/prints/patch-200.png)              |
| DELETE remover (204)           | ![DELETE](/prints/delete-204.png)            |
| Erro 400 (validação)           | ![Erro 400](/prints/erro-400.png)            |
| Erro 404 (id inexistente)      | ![Erro 404](/prints/erro-404.png)            |
| Erro 405 (verbo não permitido) | ![Erro 405](/prints/erro-405.png)            |


## Painel administrativo

Após instalar as dependências e aplicar as migrations, crie o usuário administrador no banco local:

```bash
python manage.py createsuperuser
python manage.py runserver
```

Acesse `http://127.0.0.1:8000/admin/` e entre com o usuário criado. A tela de descartes apresenta todos os campos, filtros de material, data e situação de coleta, além de pesquisa por ponto e responsável. Não publique a senha nem o banco SQLite.

## Rotas adicionais

| Verbo | Rota | Descrição | Status |
|---|---|---|---|
| GET | `/api/descartes/total_por_material/` | Soma do peso por material | 200 |
| POST | `/api/descartes/<id>/coletar/` | Marca como coletado; rejeita coleta repetida | 200/409 |

Exemplo de GET `/api/descartes/total_por_material/` com 2,50 kg de papel:

```json
[
  {"material":"papel","material_display":"Papel","total_kg":2.5},
  {"material":"plastico","material_display":"Plástico","total_kg":0.0},
  {"material":"vidro","material_display":"Vidro","total_kg":0.0},
  {"material":"metal","material_display":"Metal","total_kg":0.0}
]
```

GET `/api/descartes/resumo/` retorna a quantidade e o peso total, por exemplo `{"total_descartes":1,"peso_total_kg":2.5}`. GET `/api/descartes/1/` retorna o objeto individual no formato da resposta POST. POST `/api/descartes/1/coletar/` não exige corpo e devolve o objeto atualizado com `coletado: true`; se repetido, retorna 409 e `{"detail":"Este descarte já foi coletado."}`.

## Filtros e recursos extras

- `?material=papel&coletado=false`: filtra descartes de papel pendentes.
- `?search=Centro`: busca ponto, responsável ou material.
- `?ordering=-peso_kg`: ordena por peso decrescente.
- `?page=2`: consulta a segunda página (10 registros por página).

A listagem atual usa paginação. O exemplo GET e o print anteriores registram a versão anterior à paginação; o novo formato é:

```json
{"count":1,"next":null,"previous":null,"results":[{"id":1,"ponto_coleta":"Centro","material":"papel","peso_kg":"2.50","data":"2026-12-03","responsavel":"Maria","coletado":false}]}
```

## Testes automatizados

```bash
python manage.py test
```

Os sete testes cobrem CRUD, validações, filtros e totais, coleta repetida, registro no admin, paginação e método não permitido. O código foi validado localmente com Django 6.1.3.

## Arquitetura

Cliente → URLs/Router → ViewSet → Serializer → Model → SQLite. O Admin utiliza o mesmo model. A API é destinada à demonstração local; não é uma configuração de produção.

## Conexão do banco MySQL no DBeaver
![Conexão DBeaver](/prints/conexao-dbeaver.png)