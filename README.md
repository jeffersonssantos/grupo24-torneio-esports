# Torneio de E-sports - API de Partidas

**Grupo 24 - Tema 24: Torneio de E-sports**
Projeto Final BackEnd, Parte 1 (Entrega 1): API REST com Django e Django REST Framework.

## Integrantes

| Integrante | Responsabilidade |
|---|---|
| Jefferson Silva dos Santos | Líder, estrutura do projeto, configurações e rota auxiliar `resumo` |
| Ariele de Macedo Silva | Model `Partida`, migrations e Django Admin |
| Emanuelle Borges Rodrigues Lima | Serializer, validações, CRUD com `ModelViewSet` e filtros |
| Raimundo Jairo da Silva Dias | Ação `finalizar`, testes, README e coleção de requisições |

## Descrição do problema

Uma liga de e-sports organiza partidas entre times e precisa registrar os
resultados. Esta API permite cadastrar, consultar, alterar e remover partidas,
filtrar por status e fase e consultar um resumo por status. Também permite
finalizar uma partida informando os placares: o vencedor é definido
automaticamente e empates são recusados.

## Tecnologias

- Python 3
- Django 5.2
- Django REST Framework 3.16
- SQLite

## Como instalar e rodar

Dentro da pasta onde você quer o projeto:

```bash
git clone https://github.com/jeffersonssantos/grupo24-torneio-esports.git
cd grupo24-torneio-esports
python -m venv venv
```

Ative o ambiente virtual:

```bash
# Windows
venv\Scripts\activate

# Linux ou macOS
source venv/bin/activate
```

Instale as dependências, aplique as migrations e rode o servidor:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

A API fica em `http://127.0.0.1:8000/api/partidas/` e o painel administrativo
em `http://127.0.0.1:8000/admin/`. O comando `createsuperuser` pede um usuário
e uma senha de sua escolha para acessar o admin.

Para rodar os testes automáticos:

```bash
python manage.py test
```

## Model Partida

| Campo | Tipo | Observação |
|---|---|---|
| time_a | texto (até 100) | Nome do primeiro time |
| time_b | texto (até 100) | Nome do segundo time |
| data_hora | data e hora | Data e hora da partida |
| placar_a | inteiro positivo | Padrão 0 |
| placar_b | inteiro positivo | Padrão 0 |
| status | texto com opções | `agendada` (padrão), `em_andamento` ou `finalizada` |
| fase | texto (até 100) | Por exemplo "Quartas de final", "Semifinal", "Final" |

As partidas são listadas ordenadas por `data_hora`.

## Regras de validação

- `time_a` deve ser diferente de `time_b`.
- Os placares não podem ser negativos.
- Ao finalizar uma partida, os placares não podem ser iguais (empate retorna 400).
- Uma partida já finalizada não pode ser finalizada novamente (retorna 409).

## Endpoints

| Verbo | Rota | Descrição | Status de sucesso |
|---|---|---|---|
| GET | `/api/partidas/` | Lista as partidas (paginada) | 200 |
| POST | `/api/partidas/` | Cria uma partida | 201 |
| GET | `/api/partidas/{id}/` | Detalha uma partida | 200 |
| PUT | `/api/partidas/{id}/` | Substitui todos os campos da partida | 200 |
| PATCH | `/api/partidas/{id}/` | Altera apenas os campos enviados | 200 |
| DELETE | `/api/partidas/{id}/` | Remove a partida | 204 |
| POST | `/api/partidas/{id}/finalizar/` | Recebe os placares e define o vencedor | 200 |
| GET | `/api/partidas/resumo/` | Quantidade de partidas por status | 200 |

### Filtros na listagem

- `GET /api/partidas/?status=finalizada` filtra por status.
- `GET /api/partidas/?fase=Final` filtra por fase.
- Os filtros podem ser combinados: `GET /api/partidas/?status=agendada&fase=Semifinal`.

### Códigos de erro

| Status | Quando acontece |
|---|---|
| 400 | Dados inválidos (times iguais, placar negativo, campo faltando) ou empate na finalização |
| 404 | Partida com o `id` informado não existe |
| 405 | Verbo HTTP não permitido na rota (por exemplo, `POST` em `/api/partidas/resumo/`) |
| 409 | Tentativa de finalizar uma partida que já está finalizada |

## Exemplos de requisição e resposta

> A listagem é paginada (10 por página), por isso as partidas vêm dentro de `results`.

### GET /api/partidas/ (listar)

Resposta `200 OK`:

```json
{
    "count": 1,
    "next": null,
    "previous": null,
    "results": [
        {
            "id": 1,
            "time_a": "LOUD",
            "time_b": "FURIA",
            "data_hora": "2026-12-10T15:00:00-03:00",
            "placar_a": 0,
            "placar_b": 0,
            "status": "agendada",
            "fase": "Quartas de final"
        }
    ]
}
```

### POST /api/partidas/ (criar)

Requisição:

```json
{
    "time_a": "LOUD",
    "time_b": "FURIA",
    "data_hora": "2026-12-10T15:00:00-03:00",
    "fase": "Quartas de final"
}
```

Resposta `201 Created`:

```json
{
    "id": 1,
    "time_a": "LOUD",
    "time_b": "FURIA",
    "data_hora": "2026-12-10T15:00:00-03:00",
    "placar_a": 0,
    "placar_b": 0,
    "status": "agendada",
    "fase": "Quartas de final"
}
```

### GET /api/partidas/1/ (detalhar)

Resposta `200 OK`:

```json
{
    "id": 1,
    "time_a": "LOUD",
    "time_b": "FURIA",
    "data_hora": "2026-12-10T15:00:00-03:00",
    "placar_a": 0,
    "placar_b": 0,
    "status": "agendada",
    "fase": "Quartas de final"
}
```

### PUT /api/partidas/1/ (substituir)

O `PUT` exige todos os campos. Requisição:

```json
{
    "time_a": "LOUD",
    "time_b": "paiN",
    "data_hora": "2026-12-11T18:00:00-03:00",
    "placar_a": 0,
    "placar_b": 0,
    "status": "em_andamento",
    "fase": "Semifinal"
}
```

Resposta `200 OK`:

```json
{
    "id": 1,
    "time_a": "LOUD",
    "time_b": "paiN",
    "data_hora": "2026-12-11T18:00:00-03:00",
    "placar_a": 0,
    "placar_b": 0,
    "status": "em_andamento",
    "fase": "Semifinal"
}
```

### PATCH /api/partidas/1/ (alterar parcialmente)

O `PATCH` envia só o que muda. Requisição:

```json
{
    "status": "em_andamento"
}
```

Resposta `200 OK`: a partida completa, com o `status` atualizado.

### DELETE /api/partidas/1/ (remover)

Sem corpo na requisição. Resposta `204 No Content`, sem corpo.

### POST /api/partidas/1/finalizar/ (ação extra)

Requisição:

```json
{
    "placar_a": 2,
    "placar_b": 1
}
```

Resposta `200 OK`: a partida com os placares gravados, `status` igual a
`finalizada` e o vencedor identificado:

```json
{
    "id": 1,
    "time_a": "LOUD",
    "time_b": "paiN",
    "data_hora": "2026-12-11T18:00:00-03:00",
    "placar_a": 2,
    "placar_b": 1,
    "status": "finalizada",
    "fase": "Semifinal",
    "vencedor": "LOUD"
}
```
O vencedor é calculado a partir dos placares e devolvido na resposta; o model Partida não possui um campo para guardá-lo.

Empate (`{"placar_a": 1, "placar_b": 1}`), resposta `400 Bad Request`:

```json
{
    "erro": "Empate não é permitido. Informe um placar com vencedor."
}
```

Partida já finalizada, resposta `409 Conflict`:

```json
{
    "erro": "Esta partida já foi finalizada."
}
```

### GET /api/partidas/resumo/ (rota auxiliar)

Resposta `200 OK`:

```json
{
    "total": 10,
    "agendadas": 3,
    "em_andamento": 2,
    "finalizadas": 5
}
```

### Exemplos de erro

Dados inválidos (`POST /api/partidas/` com times iguais), resposta `400 Bad Request`:

```json
{
    "time_b": [
        "O time A e o time B devem ser diferentes."
    ]
}
```

Partida inexistente (`GET /api/partidas/9999/`), resposta `404 Not Found`:

```json
{
    "detail": "No Partida matches the given query."
}
```

## Django Admin

O model `Partida` está registrado no admin (`/admin/`) com `list_display`,
`list_filter` (status e fase) e `search_fields` (time A e time B).

## Testes

- **Automáticos:** `python manage.py test`.
- **Manuais:** coleção de requisições na pasta `docs/` (importar no Postman,
  Insomnia ou Thunder Client).

## Organização do trabalho

O grupo trabalhou com branches separadas e Pull Requests para a `main`, e cada
integrante fez ao menos 3 commits relacionados à sua parte.
