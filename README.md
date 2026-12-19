# Grupo 35 — Reciclagem e Coleta Seletiva

**Entrega 2 · Django REST Framework · MySQL 8.0 · Docker Compose**

**Integrantes:** João Victor (líder), Davilson Nascimento, Gabriel Queiroz, Gutemberg Oliveira e Samara Regina.

A API organiza o registro municipal de descartes recicláveis. Cada descarte registra o ponto de coleta, o material, o peso, a data e o responsável. Pode também ser vinculado a uma coleta.

## Instalação do zero

Tenha Git, Python 3, Docker com Compose e, para a demonstração do banco, DBeaver. Execute a aplicação Django no computador e o MySQL no Docker.

```bash
git clone https://github.com/joaovicttor-c/coleta-seletiva.git
cd coleta-seletiva
```

Copie o arquivo de exemplo para o ambiente local:

```bash
# Linux/macOS
cp .env.example .env
```

```powershell
# Windows PowerShell
Copy-Item .env.example .env
```

Edite o .env e troque os valores de MYSQL_ROOT_PASSWORD e DB_PASSWORD. Mantenha DB_HOST=127.0.0.1 e use em DB_PORT a porta publicada para o MySQL. O Django usa DB_USER, o usuário comum criado pelo Compose. Mantenha .env, venv e senhas fora do Git.

```bash
docker compose up -d --wait
docker compose ps
python -m venv venv
```

Confirme o estado healthy do serviço db. Ative o ambiente conforme seu terminal:

```bash
# Linux/macOS
source venv/bin/activate
```

```powershell
# Windows PowerShell
.\venv\Scripts\Activate.ps1
```

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py makemigrations --check --dry-run
python manage.py createsuperuser
python manage.py runserver
```

No Linux, se mysqlclient exigir compilação, instale os cabeçalhos de desenvolvimento do MySQL ou MariaDB, os do Python, um compilador e pkg-config pelo gerenciador de pacotes da distribuição. A API fica em http://127.0.0.1:8000/api/ e o Django Admin em http://127.0.0.1:8000/admin/. Crie o superusuário no ambiente local e guarde sua senha fora do Git.

## Testes automatizados

O `python manage.py test` cria um banco temporário chamado `test_` seguido do `DB_NAME` (por padrão, `test_descartes_db`) e o apaga no final. O usuário da aplicação só tem permissão sobre o banco `DB_NAME`, então é preciso autorizá-lo uma única vez a criar bancos `test_*`.

Com o container `db` em estado `healthy`, entre no MySQL como administrador e digite a senha `MYSQL_ROOT_PASSWORD` do `.env`:

```bash
docker compose exec db mysql -u root -p
```

No prompt `mysql>`, rode os comandos abaixo, trocando `descartes_user` pelo valor de `DB_USER` do seu `.env`. Atenção às crases e à barra invertida antes do `_`:

```sql
GRANT ALL PRIVILEGES ON `test\_%`.* TO 'descartes_user'@'%';
FLUSH PRIVILEGES;
EXIT;
```

Depois, rode a suíte (o resultado esperado é `OK`):

```bash
python manage.py test
```

Se aparecer `Access denied ... to database 'test_descartes_db'`, o `GRANT` não foi aplicado. Repita o comando acima. O MySQL guarda os dados e as permissões no volume `mysql_data`, então o `GRANT` precisa ser refeito sempre que o volume for apagado com `docker compose down -v`. Alterar a senha no `.env` depois da primeira inicialização não modifica usuários já gravados no volume.

## Modelo de dados

```mermaid
erDiagram
    PONTO_COLETA ||--o{ DESCARTE : recebe
    MATERIAL ||--o{ DESCARTE : classifica
    COLETA o|--o{ DESCARTE : agrupa
    PONTO_COLETA {
        bigint id PK
        string nome
        string endereco
        string bairro
        decimal capacidade_kg
    }
    MATERIAL {
        bigint id PK
        string nome UK
        text descricao
        boolean reciclavel
        decimal valor_por_kg
    }
    COLETA {
        bigint id PK
        datetime data_coleta
        decimal peso_total_kg
        string responsavel
        string status
    }
    DESCARTE {
        bigint id PK
        bigint ponto_coleta_id FK
        bigint material_id FK
        bigint coleta_id FK
        decimal peso_kg
        date data
        string responsavel
        boolean coletado
    }
```

| Entidade | Campos próprios além do ID | Relacionamentos |
|---|---|---|
| PontoColeta | nome, endereco, bairro, capacidade_kg | Um ponto recebe zero ou mais descartes. |
| Material | nome (único), descricao, reciclavel, valor_por_kg | Um material classifica zero ou mais descartes. |
| Coleta | data_coleta, peso_total_kg, responsavel, status | Uma coleta agrupa zero ou mais descartes. Status agendada ou realizada. |
| Descarte | peso_kg, data, responsavel, coletado | Um ponto e um material obrigatórios. Coleta opcional. |

| Chave estrangeira | on_delete | Motivo |
|---|---|---|
| Descarte.ponto_coleta | PROTECT | Preserva o histórico do ponto. A API devolve 409 se ele estiver em uso. |
| Descarte.material | PROTECT | Preserva a classificação dos descartes registrados. A API devolve 409 se o material estiver em uso. |
| Descarte.coleta | SET_NULL | A remoção da coleta desvincula o descarte e preserva seu registro. |

As três relações usam related_name=descartes. A API de coletas devolve os IDs dos descartes vinculados nessa lista de leitura.

## API

| Recurso | Lista e criação | Detalhe, edição e exclusão |
|---|---|---|
| Pontos de coleta | /api/pontos_coleta/ | /api/pontos_coleta/{id}/ |
| Materiais | /api/materiais/ | /api/materiais/{id}/ |
| Coletas | /api/coletas/ | /api/coletas/{id}/ |
| Descartes | /api/descartes/ | /api/descartes/{id}/ |

Na coleção, GET lista (200) e POST cria (201). No detalhe, GET consulta (200), PUT substitui (200), PATCH edita parcialmente (200) e DELETE remove (204), salvo proteção. Dados inválidos ou FKs inexistentes retornam 400, recurso inexistente retorna 404 e método não aceito retorna 405.

| Método | Rota adicional | Resultado |
|---|---|---|
| GET | /api/descartes/resumo/ | 200, quantidade e peso total, com subtotais por ponto. |
| GET | /api/descartes/total_por_material/ | 200, lista com ID, nome e peso total por material. |
| POST | /api/descartes/{id}/coletar/ | 200, marca coletado; segunda chamada retorna 409. A ação não vincula automaticamente uma coleta. |

### Exemplos JSON para POST

Envie Content-Type application/json. Crie primeiro o ponto, o material e, se desejar vinculá-la, a coleta. Troque os IDs de exemplo pelos devolvidos pela API.

**/api/pontos_coleta/**

```json
{"nome":"Ecoponto Centro","endereco":"Rua das Flores, 10","bairro":"Centro","capacidade_kg":"250.00"}
```

**/api/materiais/**

```json
{"nome":"Papel","descricao":"Papel seco e limpo","reciclavel":true,"valor_por_kg":"0.50"}
```

**/api/coletas/**

```json
{"data_coleta":"2026-12-12T09:00:00-03:00","peso_total_kg":"2.50","responsavel":"Equipe A","status":"agendada"}
```

**/api/descartes/**

```json
{"ponto_coleta":1,"material":1,"coleta":1,"peso_kg":"2.50","data":"2026-12-12","responsavel":"Equipe A","coletado":false}
```

A resposta 201 do descarte também inclui id, ponto_coleta_nome e material_nome. O campo coleta pode ser omitido ou enviado como null. Cada chave estrangeira informada deve corresponder a um registro existente.

Em GET /api/descartes/, combine ponto_coleta, material e coleta por ID, coletado=true ou false, search por ponto, material ou responsável, e ordering por data, peso_kg ou id. Exemplo de consulta:

```text
GET /api/descartes/?ponto_coleta=1&material=1&coletado=false&ordering=-peso_kg&page=1
```

A listagem de descartes retorna 10 registros por página dentro de results, com count, next e previous. Para demonstrar o 409, tente excluir o ponto ou o material associado enquanto o descarte ainda existir.

## DBeaver e evidências

Crie uma conexão MySQL com DB_HOST, DB_PORT, DB_NAME, DB_USER e DB_PASSWORD do .env. Depois do migrate, atualize o esquema e expanda Tables. Para o View Diagram, selecione as tabelas descartes_pontocoleta, descartes_material, descartes_coleta e descartes_descarte e abra o diagrama. Na captura, a árvore à esquerda mostra as tabelas do esquema e a aba Diagram mostra as três chaves estrangeiras de descartes_descarte.

![Captura de conexão ao MySQL feita pelo grupo](prints/conexao-dbeaver.png)

![DBeaver com as tabelas do esquema descartes_db e o diagrama de relacionamentos](dbeaver-tabelas-diagrama.png)

*Captura do grupo no DBeaver. As quatro tabelas do projeto aparecem junto das tabelas internas do Django.*

### Evidências da Entrega 1

Os [prints do Postman](prints/) registram o CRUD e os erros 400, 404 e 405 da versão anterior. Os exemplos desta página seguem o esquema MySQL da Entrega 2.
