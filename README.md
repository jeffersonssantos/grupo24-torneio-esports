# Torneio de E-sports - API de Partidas

**Grupo 24 - Tema 24: Torneio de E-sports**
Projeto Final BackEnd: API REST com Django e Django REST Framework.
Entrega 1: CRUD de partidas com SQLite. **Entrega 2: banco MySQL 8.0 em Docker e três novas entidades com relacionamentos.**

## Integrantes

| Integrante | Responsabilidade na Entrega 2 |
|---|---|
| Jefferson Silva dos Santos | Líder: Docker Compose, MySQL, variáveis de ambiente, conexão do Django, revisão e merges |
| Ariele de Macedo Silva | Modelagem: models Time, Jogador e Campeonato, relacionamentos, migrations, admin e diagrama ER |
| Emanuelle Borges Rodrigues Lima | API: serializers, CRUDs, rotas, filtros, erro 409 e adaptação da Partida |
| Raimundo Jairo da Silva Dias | Qualidade e documentação: testes, README, evidências do DBeaver e coleção Postman |

## Descrição do problema

Uma liga de e-sports organiza partidas entre times e precisa registrar os resultados. Na Entrega 1 a API cadastrava partidas, com os times escritos como texto.

Na Entrega 2, **times, jogadores e campeonatos viram cadastros próprios**, guardados em um banco MySQL: cada partida passa a ligar dois times a um campeonato, e cada jogador pertence a um time. A API impede apagar um time ou campeonato que ainda está em uso, mantendo o histórico das partidas.

## Tecnologias

- Python 3
- Django 5.2 e Django REST Framework 3.16
- MySQL 8.0 em Docker (Docker Compose)
- mysqlclient e python-dotenv

## Como rodar do zero

**Pré-requisitos:** Git, Python 3 e Docker Desktop instalados (não instale o MySQL na máquina).

**1. Clonar o repositório**

```bash
git clone https://github.com/jeffersonssantos/grupo24-torneio-esports.git
cd grupo24-torneio-esports
```

**2. Criar o arquivo `.env` a partir do exemplo e trocar as senhas**

```bash
# Windows (cmd ou PowerShell)
copy .env.example .env

# Linux ou macOS
cp .env.example .env
```

Abra o `.env` e troque os valores `troque_esta_senha...` por senhas de sua escolha. Use a mesma senha em `MYSQL_PASSWORD` e `DB_PASSWORD`. O `.env` não vai para o Git.

**3. Subir o MySQL no Docker**

```bash
docker compose up -d
docker compose ps
```

Aguarde o serviço `db` aparecer como **healthy** (pode levar cerca de 30 segundos na primeira vez).

**4. Criar o ambiente virtual e instalar as dependências**

```bash
python -m venv venv

# Windows
venv\Scripts\activate
# Linux ou macOS
source venv/bin/activate

pip install -r requirements.txt
```

**5. Aplicar as migrations, criar o superusuário e rodar**

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

A API fica em `http://127.0.0.1:8000/api/` e o painel administrativo em `http://127.0.0.1:8000/admin/`.

**6. Rodar os testes automáticos**

```bash
python manage.py test
```

### Se algo der errado

| Problema | O que fazer |
|---|---|
| O serviço `db` não fica `healthy` | Veja os logs com `docker compose logs db` |
| Porta 3306 já está em uso | Troque `MYSQL_PORT` e `DB_PORT` no `.env` (por exemplo, para 3307) e suba de novo |
| `Access denied` ao rodar os testes | O Django cria um banco temporário `test_...`; o usuário da aplicação precisa de permissão para isso (ver `docker/init`). Se o volume já existia, rode `docker compose down -v` e suba de novo |
| Erro ao instalar `mysqlclient` | Confira a versão do Python e atualize o pip (`python -m pip install --upgrade pip`) |

## Modelagem do banco

### Diagrama ER

```mermaid
erDiagram
    CAMPEONATO ||--o{ PARTIDA : "reune"
    TIME ||--o{ PARTIDA : "joga como time_a"
    TIME ||--o{ PARTIDA : "joga como time_b"
    TIME ||--o{ JOGADOR : "possui"

    CAMPEONATO {
        int id PK
        string nome
        int ano
        string formato
        date data_inicio
    }
    TIME {
        int id PK
        string nome UK
        string sigla UK
        string cidade
        date data_fundacao
    }
    JOGADOR {
        int id PK
        string nome
        string nickname UK
        string funcao
        bool ativo
        int time_id FK
    }
    PARTIDA {
        int id PK
        int time_a_id FK
        int time_b_id FK
        int campeonato_id FK
        datetime data_hora
        int placar_a
        int placar_b
        string status
        string fase
    }
```

### Entidades e relacionamentos

| Entidade | Campos | Relacionamentos | `on_delete` | Motivo |
|---|---|---|---|---|
| **Campeonato** | nome e ano (únicos em conjunto), formato (`pontos_corridos` ou `mata_mata`), data_inicio | uma partida pertence a um campeonato | `PROTECT` (na Partida) | Um campeonato que já tem partidas registradas não pode sumir sem perder o histórico |
| **Time** | nome (único), sigla (único), cidade, data_fundacao | uma partida tem dois times; um jogador pertence a um time | `PROTECT` (na Partida e no Jogador) | O time é histórico das partidas; apagar um time apagaria resultados |
| **Jogador** | nome, nickname (único), funcao, ativo | `time` → Time | `PROTECT` | Evita apagar um time e perder o vínculo dos jogadores sem querer |
| **Partida** | data_hora, placar_a, placar_b, status, fase | `time_a`, `time_b` → Time; `campeonato` → Campeonato | `PROTECT` | Mantém a integridade das chaves estrangeiras |

As duas chaves de `Partida` para `Time` usam `related_name` diferentes (`partidas_como_a` e `partidas_como_b`), porque duas chaves para a mesma tabela não podem ter o mesmo caminho de volta.

### Evidências no DBeaver

Conexão com o MySQL:

![Conexão no DBeaver](docs/evidencias/dbeaver-conexao-mysql.png)

Tabelas criadas pelo Django:

![Tabelas no DBeaver](docs/evidencias/dbeaver-tabelas-mysql.png)

Diagrama gerado no DBeaver (View Diagram):

![Diagrama no DBeaver](docs/evidencias/dbeaver-diagrama.png)

## Endpoints

| Verbo | Rota | Descrição | Sucesso |
|---|---|---|---|
| GET / POST | `/api/times/` | Lista (paginada) e cria times | 200 / 201 |
| GET / PUT / PATCH / DELETE | `/api/times/{id}/` | Detalha, altera e remove um time | 200 / 200 / 200 / 204 |
| GET / POST | `/api/jogadores/` | Lista e cria jogadores | 200 / 201 |
| GET / PUT / PATCH / DELETE | `/api/jogadores/{id}/` | Detalha, altera e remove um jogador | 200 / 200 / 200 / 204 |
| GET / POST | `/api/campeonatos/` | Lista e cria campeonatos | 200 / 201 |
| GET / PUT / PATCH / DELETE | `/api/campeonatos/{id}/` | Detalha, altera e remove um campeonato | 200 / 200 / 200 / 204 |
| GET / POST | `/api/partidas/` | Lista e cria partidas | 200 / 201 |
| GET / PUT / PATCH / DELETE | `/api/partidas/{id}/` | Detalha, altera e remove uma partida | 200 / 200 / 200 / 204 |
| POST | `/api/partidas/{id}/finalizar/` | Recebe os placares e define o vencedor | 200 |
| GET | `/api/partidas/resumo/` | Quantidade de partidas por status | 200 |

**Filtros na listagem de partidas:** `?status=`, `?fase=`, `?campeonato=<id>`, `?time_a=<id>` e `?time_b=<id>`. Podem ser combinados.

### Erros

| Status | Quando acontece |
|---|---|
| 400 | Dados inválidos: times iguais, placar negativo, valor único repetido (nome, sigla, nickname), `id` de time ou campeonato que não existe, empate ao finalizar |
| 404 | Registro com o `id` informado não existe |
| 405 | Verbo HTTP não permitido na rota |
| 409 | Apagar um time ou campeonato que está em uso, ou finalizar uma partida já finalizada |

## Exemplos de requisição e resposta

<!-- CONFERIR: copiar as respostas reais do Postman depois que a API estiver integrada -->

### Time

`POST /api/times/`

```json
{
    "nome": "LOUD",
    "sigla": "LOUD",
    "cidade": "São Paulo",
    "data_fundacao": "2019-03-10"
}
```

Resposta `201 Created`:

```json
{
    "id": 1,
    "nome": "LOUD",
    "sigla": "LOUD",
    "cidade": "São Paulo",
    "data_fundacao": "2019-03-10"
}
```

### Campeonato

`POST /api/campeonatos/`

```json
{
    "nome": "Campeonato Brasileiro",
    "ano": 2026,
    "formato": "mata_mata",
    "data_inicio": "2026-03-01"
}
```

Resposta `201 Created`:

```json
{
    "id": 1,
    "nome": "Campeonato Brasileiro",
    "ano": 2026,
    "formato": "mata_mata",
    "data_inicio": "2026-03-01"
}
```

### Jogador

`POST /api/jogadores/`

```json
{
    "nome": "Bruno Lima",
    "nickname": "brLima",
    "funcao": "Entry",
    "ativo": true,
    "time": 1
}
```

Resposta `201 Created`:

```json
{
    "id": 1,
    "nome": "Bruno Lima",
    "nickname": "brLima",
    "funcao": "Entry",
    "ativo": true,
    "time": 1
}
```

### Partida (com chaves estrangeiras)

`POST /api/partidas/`: os times e o campeonato são enviados pelo `id`.

```json
{
    "time_a": 1,
    "time_b": 2,
    "campeonato": 1,
    "data_hora": "2026-12-10T15:00:00-03:00",
    "fase": "Quartas de final"
}
```

Resposta `201 Created`:

```json
{
    "id": 1,
    "time_a": 1,
    "time_b": 2,
    "campeonato": 1,
    "data_hora": "2026-12-10T15:00:00-03:00",
    "placar_a": 0,
    "placar_b": 0,
    "status": "agendada",
    "fase": "Quartas de final"
}
```

### Finalizar uma partida

`POST /api/partidas/1/finalizar/`

```json
{
    "placar_a": 2,
    "placar_b": 1
}
```

Resposta `200 OK`: a partida com `"status": "finalizada"` e o nome do time vencedor em `"vencedor": "LOUD"`.

### Erros de relacionamento

Time que não existe (`POST /api/partidas/` com `"time_a": 9999`), resposta `400 Bad Request`:

```json
{
    "time_a": [
        "Pk inválido \"9999\" - O time A informado não existe."
    ]
}
```

Apagar um time que já tem partidas (`DELETE /api/times/1/`), resposta `409 Conflict`:

```json
{
    "erro": "Este registro está em uso e não pode ser removido."
}
```

## Django Admin

Time, Jogador, Campeonato e Partida estão registrados em `/admin/` com `list_display`, `list_filter` e `search_fields`.

## Testes

```bash
python manage.py test
```

Os testes cobrem o CRUD de partidas, times, jogadores e campeonatos, os filtros, a ação `finalizar`, os erros 400, 404, 405 e 409, e a integridade referencial (`PROTECT`, `related_name` e campos únicos). Os testes rodam em um banco temporário, sem mexer nos dados reais.

A coleção de requisições do Postman está em `docs/`. Para usá-la, importe o arquivo `.json` no Postman e rode as requisições em ordem, com o banco vazio e o servidor ligado.

## Organização do trabalho

O grupo trabalhou com branches separadas e Pull Requests para a `main`. Cada integrante fez ao menos 3 commits novos para a Entrega 2.
