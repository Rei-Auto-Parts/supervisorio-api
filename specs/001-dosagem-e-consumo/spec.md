# 001 — Dosagem e consumo

## Objetivo

Acompanhar, em qualquer período, quanto se molda, quanta areia e aditivo se usa e quanto a pesagem se afasta da receita.

## Regras

- **RN-1** Na VICK cada lado do molde é um registro: 2 registros = 1 molde. Na FBO-XII, 1 registro = 1 molde.
- **RN-2** A moldadora FBO não opera mais. Fica fora por padrão e só aparece quando pedida pelo nome.
- **RN-3** Leitura fora da faixa válida do componente (`app.component`) é falha de balança: não entra nas contas, e a API informa quantas foram ignoradas. A batelada continua contada.
- **RN-4** O desvio só usa bateladas com receita gravada e compara as somas (real ÷ receita − 1).
- **RN-5** Não há tolerância definida: a API informa o desvio, sem julgar certo ou errado.
- **RN-6** Período que começa no dia 1 compara com os meses anteriores (mês cheio com mês cheio; mês em andamento com os mesmos dias). Os demais, com a mesma quantidade de dias imediatamente antes.
- **RN-7** O período anterior só é base de comparação (`comparable`) se teve ao menos metade dos dias com dados do atual.
- **RN-8** Sem granularidade pedida: até 45 dias, por dia; até 190, por semana; até 4 anos, por mês; acima, por ano. Todo ponto do eixo aparece, mesmo sem produção.
- **RN-9** Sincronização atrasada: alguma tabela há mais de 30 minutos sem sucesso.

## Faixas válidas (a confirmar com a areia)

| Componente | De | Até |
|---|---|---|
| Areia de retorno | 100 kg | 700 kg |
| Bentonita, bentonita importada, carvão | 0 kg | 20 kg |
| Dextrina | 0 kg | 10 kg |
| Água | 0 | 50 |

## Limitações dos dados

- Parte das bateladas antigas não tem a receita gravada.
- Quase não há dados entre fevereiro de 2025 e janeiro de 2026.
- O dia é o do calendário: um turno que passa da meia-noite se divide em dois dias.
