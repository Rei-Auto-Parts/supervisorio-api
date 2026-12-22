from datetime import datetime, timedelta

from behave import given, then, when

from tests.support.source_tables_fixture import insert_batch, insert_molds


@given('{count:d} registros da "{machine}" em "{day}"')
def step_molds(context, count, machine, day):
    start = datetime.fromisoformat(f"{day}T08:00:00")
    insert_molds(
        context.engine, machine, *(start + timedelta(minutes=index) for index in range(count))
    )


@given(
    'uma batelada no "{mixer}" em "{day}" com {actual:g} kg de areia '
    "para uma receita de {target:g} kg"
)
def step_batch(context, mixer, day, actual, target):
    moment = datetime.fromisoformat(f"{day}T08:00:00")
    insert_batch(context.engine, mixer, moment, p_areia_retorno=actual, r_areia_retorno=target)


@when('consulto o consumo de "{start}" a "{end}"')
def step_consumption(context, start, end):
    params = {"start": start, "end": end}
    context.body = context.client.get("/api/consumption/summary", params=params).json()


@when('consulto a dosagem de "{start}" a "{end}"')
def step_dosing(context, start, end):
    params = {"start": start, "end": end}
    context.body = context.client.get("/api/dosing/summary", params=params).json()


@then('a "{machine}" tem {molds:d} moldes')
def step_check_molds(context, machine, molds):
    totals = {item["machine"]: item["molds"] for item in context.body["current"]["machines"]}
    assert totals[machine] == molds, totals


@then("o desvio da areia é de {deviation:g}%")
def step_check_deviation(context, deviation):
    assert abs(context.body["current"][0]["deviation_pct"] - deviation) < 0.001, context.body
