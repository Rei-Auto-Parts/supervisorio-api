# supervisorio-api

API interna da fundição que lê os dados do supervisório, copiados pelo
[supervisorio-sincronizador](https://github.com/Rei-Auto-Parts/supervisorio-sincronizador), e os
entrega prontos para o painel [supervisorio-web](https://github.com/Rei-Auto-Parts/supervisorio-web).
Stack: Python 3.12, FastAPI, SQLAlchemy, Alembic e PostgreSQL.

As regras estão em [`specs/`](specs/) e os princípios do projeto em [`.specify/project.md`](.specify/project.md).

## Rotas

| Rota | O que devolve |
|---|---|
| `GET /api/options` | Datas, moldadoras e misturadores existentes nos dados |
| `GET /api/consumption/summary` | Moldes, bateladas e areia do período e do anterior |
| `GET /api/consumption/series` | O mesmo por dia, semana, mês ou ano |
| `GET /api/dosing/summary` | Real contra receita, por componente |
| `GET /api/dosing/series` | Desvio de um componente ao longo do tempo, por misturador |
| `GET /api/flow` | Areia de cada misturador para cada moldadora |
| `GET /api/consumption/components` | Consumo de cada componente ao longo do tempo |
| `GET /api/production/pace` | Ritmo por hora e intervalos sem molde |
| `GET /api/recipes` | Receitas usadas e ajustes feitos nelas |
| `GET /api/alarms` | Falhas e avisos: totais, áreas, ranking e horários |
| `GET /api/alarms/series` | Falhas e avisos ao longo do tempo |
| `GET /api/batches` | Bateladas, uma a uma |
| `GET /api/sync-status` | Se os dados estão chegando |
| `GET /api/health` | Estado da API e do banco |

Período: `start` e `end` (`AAAA-MM-DD`, inclusivos). Filtros repetíveis: `machine` e `mixer`.
Documentação interativa em `/api/docs`.

## Desenvolvimento

Tudo roda em Docker, pelo `Makefile` em `app/`.

```bash
cd app
make infra      # builda a imagem e sobe o serviço dev e um Postgres descartável
make install    # instala as dependências
make init       # cria as tabelas de origem vazias e aplica as migrations
make seed       # preenche o banco descartável com produção inventada
make run        # API em http://localhost:8001/api/docs
make validate   # fmt, lint, test, cover (mínimo 90%), it e bdd
make down       # derruba os containers
```

## Implantação no Easypanel

1. **Usuário do banco** (uma vez): troque a senha em [`docs/criar-usuario.sql`](docs/criar-usuario.sql)
   e rode-o no banco `supervisorio` como administrador. O sincronizador já precisa ter criado as
   tabelas.
2. **Serviço**: App com este repositório, branch `main`, caminho de build `/app`, build por
   `Dockerfile`, porta interna `8000`.
3. **Variáveis**: veja [`app/.env.example`](app/.env.example). Se a senha tiver `@` ou outro
   caractere especial, escreva-a codificada na `DATABASE_URL`.
4. As migrations do schema `app` rodam sozinhas ao subir.

A API não tem login: não publique o domínio dela na internet.
