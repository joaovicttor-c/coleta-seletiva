**Tema:** Grupo 35 - Reciclagem e Coleta Seletiva

## Integrantes

João Victor (Líder)
Davilson Nascimento
Gabriel Queiroz
Gutemberg Oliveira
Samara Regina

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

6. (Opcional) Crie um superusuário para acessar o admin:

```bash
python manage.py createsuperuser
```

7. Rode o servidor:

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
