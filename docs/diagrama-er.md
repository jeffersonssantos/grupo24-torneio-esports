# Diagrama ER — Torneio de E-sports

O diagrama representa os models da Entrega 2. O Django cria automaticamente
as chaves primárias `id`; cada ForeignKey cria uma coluna com sufixo `_id`.

```mermaid
erDiagram
    TIME ||--o{ JOGADOR : jogadores
    TIME ||--o{ PARTIDA : partidas_como_a
    TIME ||--o{ PARTIDA : partidas_como_b
    CAMPEONATO ||--o{ PARTIDA : partidas

    TIME {
        bigint id PK
        varchar_80 nome UK
        varchar_5 sigla UK
        varchar_80 cidade
        date data_fundacao
    }

    CAMPEONATO {
        bigint id PK
        varchar_100 nome
        int ano
        varchar_20 formato
        date data_inicio
    }

    JOGADOR {
        bigint id PK
        varchar_120 nome
        varchar_40 nickname UK
        varchar_30 funcao
        boolean ativo
        bigint time_id FK
    }

    PARTIDA {
        bigint id PK
        bigint time_a_id FK
        bigint time_b_id FK
        bigint campeonato_id FK
        datetime data_hora
        int placar_a
        int placar_b
        varchar_20 status
        varchar_100 fase
    }
```

## Como ler

- `PK`: chave primária, identificador único de cada registro.
- `FK`: chave estrangeira, referência ao identificador de outro registro.
- `UK`: campo com valor único.
- `||--o{`: cada registro do lado direito pertence a exatamente um registro
  do lado esquerdo; o registro do lado esquerdo pode ter zero ou vários filhos.
- `varchar_N` indica texto de até N caracteres. Os tipos do diagrama resumem
  os campos dos models, sem reproduzir todos os detalhes físicos do MySQL.

## Relacionamentos

| Campo Django | Coluna no MySQL | Referência | on_delete | related_name |
| --- | --- | --- | --- | --- |
| `Jogador.time` | `time_id` | `Time.id` | `PROTECT` | `jogadores` |
| `Partida.time_a` | `time_a_id` | `Time.id` | `PROTECT` | `partidas_como_a` |
| `Partida.time_b` | `time_b_id` | `Time.id` | `PROTECT` | `partidas_como_b` |
| `Partida.campeonato` | `campeonato_id` | `Campeonato.id` | `PROTECT` | `partidas` |

Todos os relacionamentos são obrigatórios e muitos para um (N:1).
As duas relações com `Time` representam os papéis A e B na partida.
Não há relação muitos para muitos neste tema.

O `PROTECT` impede, pelo Django, a exclusão de times com jogadores ou partidas
vinculados e de campeonatos com partidas. Assim, evita apagar referências
necessárias ao elenco e ao histórico das partidas. O tratamento do erro como
resposta HTTP 409 pertence à implementação da API.

## Unicidade e opções

- `Time.nome` e `Time.sigla` são únicos individualmente.
- `Jogador.nickname` é único.
- Em `Campeonato`, a combinação de `nome` e `ano` é única, pela constraint
  `campeonato_nome_ano_unicos`. O nome pode se repetir em anos diferentes.
- `Campeonato.formato`: `pontos_corridos` ou `mata_mata`.
- `Partida.status`: `agendada`, `em_andamento` ou `finalizada`.
- Os placares e o ano usam `PositiveIntegerField`, que aceita zero e valores
  positivos. `Jogador.ativo` começa como verdadeiro.

## Aplicação das migrations

As migrations `0001` e `0002` da Entrega 1 foram preservadas. A `0003` cria
as novas entidades e os relacionamentos, a `0004` torna o campeonato
obrigatório e a `0005` ajusta os nomes exibidos para Jogador/Jogadores.

Essa sequência foi preparada para instalação em um MySQL vazio. Ela não
converte automaticamente os nomes de times de partidas antigas em cadastros
de Time nem define o campeonato dessas partidas. Um banco com dados da
Entrega 1 exige planejamento e uma migration de dados antes dessa conversão.
