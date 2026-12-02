# Grupo 24 - Torneio de E-sports

Projeto da Entrega 1 do desafio de Django do Trilhas Inova Maranhao.

## Tecnologias

- Python 3
- Django
- Django REST Framework
- SQLite

## Como preparar o ambiente

No terminal, dentro da pasta do projeto:

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

Linux ou macOS:

```bash
source venv/bin/activate
```

Instale as dependencias:

```bash
pip install -r requirements.txt
```

Quando o model Partida estiver implementado:

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

## Rota auxiliar

Depois que o model `Partida` for criado pelo integrante responsavel pela modelagem, a rota abaixo apresenta a quantidade de partidas por status:

```http
GET /api/partidas/resumo/
```

Exemplo de resposta:

```json
{
    "total": 10,
    "agendadas": 3,
    "em_andamento": 2,
    "finalizadas": 5
}
```

As rotas do CRUD serao integradas em `partidas/urls.py` pelo integrante responsavel pela API.
