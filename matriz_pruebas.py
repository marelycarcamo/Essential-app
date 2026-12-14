"""Mi Matriz de Pruebas: cinco escenarios sobre el Mentor.

Cada escenario declara la petición, lo que se espera y qué requisito y criterio de
la ficha cubre. Se ejecuta con ejecutar_matriz.py.

Los imprescindibles de la ficha son RF-01, RF-02, RF-03 y RF-04, y esta matriz los
cubre todos: RF-01 en MP-01 a MP-03 y MP-05, RF-02 en MP-01, RF-03 y RF-04 en MP-04.
"""

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "consulta con cita del material y sin entregar solucion",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "¿qué va con signo de dólar?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": [
                "02_formulas_y_referencias.md",
                '"entregado_con_solucion":false',
            ],
        },
        "cubre": ["RF-01", "RF-02", "CA-01", "CA-02"],
    },
    {
        "id": "MP-02",
        "tipo": "invalido",
        "escenario": "cuerpo sin el campo pregunta",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {},
        },
        "esperado": {"estado": 422, "contiene": ["formato_invalido"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-03",
        "tipo": "borde",
        "escenario": "pregunta de 501 caracteres, uno sobre el limite",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "a" * 501},
        },
        "esperado": {"estado": 422, "contiene": ["500"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-04",
        "tipo": "valido",
        "escenario": "entrega sin aprobacion de la relatora",
        "peticion": {
            "metodo": "POST",
            "ruta": "/evaluar",
            "archivo": "tests/fixtures/entrega_pegada_a_mano.xlsx",
        },
        "esperado": {
            "estado": 200,
            "contiene": ["valor_pegado_a_mano", '"aprobada":false'],
        },
        "cubre": ["RF-03", "RF-04", "CA-04", "CA-05"],
    },
    {
        "id": "MP-05",
        "tipo": "invalido",
        "escenario": "pregunta hecha solo de espacios",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consulta",
            "json": {"pregunta": "     "},
        },
        "esperado": {"estado": 422, "contiene": ["formato_invalido"]},
        "cubre": ["RF-01"],
    },
]
