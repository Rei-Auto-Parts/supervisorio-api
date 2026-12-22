# 002 — Produção, consumo, receitas e alarmes

## Rotas

| Rota | O que devolve |
|---|---|
| `GET /api/flow` | Areia de cada misturador para cada moldadora |
| `GET /api/consumption/components` | Consumo de cada componente ao longo do tempo |
| `GET /api/production/pace` | Ritmo por hora e dia da semana, e intervalos sem molde |
| `GET /api/recipes` | Receitas usadas, ajuste atual e mudanças |
| `GET /api/alarms` | Totais, áreas, ranking, horários e alarmes sem normalização |
| `GET /api/alarms/series` | Falhas e avisos ao longo do tempo, ou de um alarme só |

## Regras

- **RN-10** O supervisório **não grava tempo de parada** de nenhuma moldadora (banco conferido em 22/12/2026: só existem as 6 tabelas copiadas). O tempo sem molde é **calculado** pelo intervalo entre registros.
- **RN-11** Intervalo sem molde: de 5 minutos a 4 horas. Acima de 4 horas aparece à parte, fora do total, por costumar ser fim de turno, domingo ou férias.
- **RN-12** A falha citada num intervalo é a mais longa que começou dentro dele. É coincidência no tempo, não causa provada.
- **RN-13** O supervisório grava duas linhas por alarme (ligou e normalizou); a view `app.alarm` junta as duas numa ocorrência.
- **RN-14** Alarme que liga e desliga no mesmo segundo é "sinal piscando": só é contado à parte. Em 04/12/2026 isso gerou milhares de registros.
- **RN-15** Prioridade 1 é falha; as demais são aviso.
- **RN-16** A área do alarme sai do texto da mensagem.
- **RN-17** O tempo em falha soma cada falha; duas ao mesmo tempo contam duas vezes.
- **RN-18** Ajuste de receita é a mudança de um valor entre uma batelada e a anterior da **mesma receita no mesmo misturador**.
