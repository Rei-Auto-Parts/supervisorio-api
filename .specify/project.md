# supervisorio-api

> Identidade e princípios **deste** projeto. Este arquivo **é versionado** — é o que o time
> compartilha. Os princípios da organização ficam em `.specify/memory/constitution.md`, que o
> `/bu:constitution` gera a cada clone e o `.gitignore` mantém fora do git.

## Identidade

- **Projeto**: supervisorio-api
- **Tipo**: api
- **Stack**: Python 3.12, FastAPI, SQLAlchemy 2.x, Alembic, Pydantic v2 (pydantic-settings), psycopg 3, PostgreSQL
- **Domínio**: API interna da fundição que transforma os dados do supervisório (areia, moldagem) em informação de acompanhamento. Não é monitor de produção em tempo real.
- **Cobertura mínima acordada**: 90%

## Contexto

- O supervisório grava num SQL Server. O `supervisorio-sincronizador` copia as tabelas a cada 10 minutos para o Postgres, banco `supervisorio`, schema `public`.
- Deploy: VPS Linux interna com Easypanel; o app é construído a partir do `Dockerfile` de `app/`. Postgres no host interno `banco_dados_postgres`, porta `5432`.
- Todas as rotas ficam sob `/api`; a documentação OpenAPI fica em `/api/docs`.

## Princípios específicos deste projeto

> Cada princípio declara o que **proíbe**.

### Princípio 1 — O schema `public` é somente leitura

Só o sincronizador escreve no `public`. **Proíbe**: criar, alterar, apagar ou escrever nele. O que é da API mora no schema `app`.

### Princípio 2 — Regra de negócio dos dados mora nas views

Molde da VICK, união dos misturadores e leitura válida são definidos **uma vez**, nas views do schema `app`. **Proíbe**: repetir essas regras em consulta, caso de uso ou no front.

### Princípio 3 — Nada fixo que muda com o tempo

Datas, moldadoras e misturadores vêm dos dados ou de tabela. **Proíbe**: ano, mês ou máquina fixos em rota ou caso de uso.

### Princípio 4 — Horário local, sem conversão de fuso

As datas do supervisório são locais e sem fuso. **Proíbe**: converter fuso delas. A única conversão é a de `ultimo_sucesso`, que o banco guarda com fuso.

### Princípio 5 — Só o banco `supervisorio`

O Postgres hospeda outros bancos em produção. **Proíbe**: acessar qualquer outro. Desenvolvimento e testes usam o Postgres descartável do compose.

### Princípio 6 — Sem autenticação por enquanto

Só a rede da empresa acessa. **Proíbe**: login ou controle de acesso até que uma spec o peça.

### Princípio 7 — Sem segredos versionados

**Proíbe**: commitar `.env`, senha ou DSN com credencial.
