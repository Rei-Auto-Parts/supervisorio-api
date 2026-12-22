# language: pt
Funcionalidade: Dosagem e consumo

  Cenário: dois registros da VICK valem um molde
    Dado 6 registros da "VICK" em "2026-11-27"
    Quando consulto o consumo de "2026-11-01" a "2026-11-30"
    Então a "VICK" tem 3 moldes

  Cenário: o desvio mostra quanto a areia passou da receita
    Dado uma batelada no "MT-1" em "2026-11-27" com 533.5 kg de areia para uma receita de 485 kg
    Quando consulto a dosagem de "2026-11-01" a "2026-11-30"
    Então o desvio da areia é de 10.0%

  Cenário: a fábrica parada não vira erro
    Quando consulto o consumo de "2026-12-01" a "2026-12-22"
    Então a "VICK" tem 0 moldes
