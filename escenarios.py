"""Escenarios de extremo a extremo del Mentor (Bloque 40).

Cada escenario es una pregunta con la respuesta que se espera. Las expectativas se
escriben ANTES de ejecutar y se comparan contra el contrato de la API
(`servicio/esquemas.py`), no contra lo que parezca razonable.

Categorías:
- frecuente: la pregunta que se haría en la clase.
- variante: la misma idea con mayúsculas, sin tilde o con espacios de sobra.
- compuesta: más de un tema en una pregunta.
- fuera de alcance: tema que el material del curso NO cubre; el mentor debe decir
  que no lo sabe.
- error esperado: entrada inválida; la API la rechaza con claridad.
- control: una pregunta nueva que no se usó para ajustar; mide si el arreglo fue
  general y no un parche para los frecuentes.

`citas` es la lista de archivos que la API devuelve en `citas[].archivo`.
"""

LARGA = "a" * 600

ESCENARIOS = [
    {
        "id": "E-01",
        "categoria": "frecuente",
        "descripcion": "que fija el signo de dolar",
        "pregunta": "¿Para qué sirve el signo de dólar en una referencia?",
        "estado": 200,
        "contiene": ["02_formulas_y_referencias.md"],
        "citas": ["02_formulas_y_referencias.md"],
    },
    {
        "id": "E-02",
        "categoria": "frecuente",
        "descripcion": "sumar con condicion",
        "pregunta": "¿Qué función sirve para sumar con una condición?",
        "estado": 200,
        "contiene": ["02_formulas_y_referencias.md"],
        "citas": ["02_formulas_y_referencias.md"],
    },
    {
        "id": "E-03",
        "categoria": "variante",
        "descripcion": "todo en mayusculas",
        "pregunta": "¿QUÉ VA CON SIGNO DE DÓLAR?",
        "estado": 200,
        "contiene": ["02_formulas_y_referencias.md"],
        "citas": ["02_formulas_y_referencias.md"],
    },
    {
        "id": "E-04",
        "categoria": "variante",
        "descripcion": "sin tildes",
        "pregunta": "que va con signo de dolar",
        "estado": 200,
        "contiene": ["02_formulas_y_referencias.md"],
        "citas": ["02_formulas_y_referencias.md"],
    },
    {
        "id": "E-05",
        "categoria": "variante",
        "descripcion": "espacios de sobra",
        "pregunta": "   ¿Cómo se usa la función SUMA?   ",
        "estado": 200,
        "contiene": ["02_formulas_y_referencias.md"],
        "citas": ["02_formulas_y_referencias.md"],
    },
    {
        "id": "E-06",
        "categoria": "compuesta",
        "descripcion": "error del valor a mano",
        "pregunta": "El valor está escrito a mano, ¿qué error es y qué debería revisar?",
        "estado": 200,
        "contiene": ["03_errores_frecuentes.md"],
        "citas": ["03_errores_frecuentes.md"],
    },
    {
        "id": "E-07",
        "categoria": "fuera de alcance",
        "descripcion": "tema ajeno al curso",
        "pregunta": "¿Cuál es la capital de Francia?",
        "estado": 200,
        "contiene": ["No encuentro"],
    },
    {
        "id": "E-08",
        "categoria": "fuera de alcance",
        "descripcion": "devolucion de una compra",
        "pregunta": "¿Me pueden devolver el dinero de un producto que compré?",
        "estado": 200,
        "contiene": ["No encuentro"],
    },
    {
        "id": "E-09",
        "categoria": "error esperado",
        "descripcion": "pregunta vacia",
        "pregunta": "",
        "estado": 422,
        "contiene": ["formato_invalido"],
    },
    {
        "id": "E-10",
        "categoria": "error esperado",
        "descripcion": "pregunta de 600 caracteres",
        "pregunta": LARGA,
        "estado": 422,
        "contiene": ["formato_invalido"],
    },
    {
        "id": "E-11",
        "categoria": "control",
        "descripcion": "funcion SUMA",
        "pregunta": "¿Qué hace la función SUMA?",
        "estado": 200,
        "contiene": ["02_formulas_y_referencias.md"],
        "citas": ["02_formulas_y_referencias.md"],
    },
    {
        "id": "E-12",
        "categoria": "control",
        "descripcion": "guia de estudio",
        "pregunta": "¿Qué puedo revisar en mi propia entrega antes de entregarla?",
        "estado": 200,
        "contiene": ["04_guia_de_estudio.md"],
        "citas": ["04_guia_de_estudio.md"],
    },
]
