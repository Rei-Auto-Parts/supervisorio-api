-- Cria o usuário da API no banco `supervisorio`. Rodar UMA vez, conectado ao banco
-- `supervisorio` com o usuário administrador do Postgres. Troque a senha antes de rodar.
--
-- A API lê as tabelas do sincronizador (schema public) e só escreve no schema app.

CREATE ROLE supervisorio_api LOGIN PASSWORD 'TROQUE_ESTA_SENHA';

GRANT CONNECT, CREATE ON DATABASE supervisorio TO supervisorio_api;
GRANT USAGE ON SCHEMA public TO supervisorio_api;
GRANT SELECT ON
    public.producao_fboxii_db,
    public.producao_vick_db,
    public.producao_mt1_db,
    public.producao_mt2_db,
    public.alarmhistory,
    public.sincronizacao_status
TO supervisorio_api;
