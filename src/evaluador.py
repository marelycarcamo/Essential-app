"""Evaluador determinista de una entrega del ejercicio de ventas.

Por qué el veredicto lo pone el código y no el modelo
-----------------------------------------------------
La rúbrica del curso (``corpus/01_rubrica_ejercicio.md``) tiene tres criterios y
los tres se pueden comprobar leyendo el archivo: hay fórmula o no hay, el valor
coincide o no, el rango apunta donde debe o no. Un modelo de lenguaje no aporta
nada a esa comprobación y sí puede equivocarse: si el veredicto dependiera de él,
el criterio de aceptación "coincide con la corrección manual en 8 de 10 entregas"
mediría la estabilidad del modelo, no la calidad de la corrección.

El modelo se usa después, para redactar la retroalimentación a partir del
veredicto ya calculado. Esa separación es una decisión de arquitectura (D-07 en
``decisiones.md``) y es lo que hace que el caso difícil de la demo —el valor
correcto sin fórmula que produce— se detecte siempre igual.

Cómo se lee un ``.xlsx``
------------------------
Se abre el archivo dos veces:

- ``data_only=False`` devuelve el **texto de la fórmula** de cada celda.
- ``data_only=True`` devuelve el **valor cacheado** que Excel guardó la última vez
  que recalculó.

Hacen falta los dos: con solo las fórmulas no se sabe si el resultado es correcto,
y con solo los valores no se distingue un cálculo de un número pegado a mano, que
es justo lo que este evaluador existe para detectar.

Advertencia sobre el valor cacheado
-----------------------------------
``openpyxl`` **no calcula** fórmulas: si el archivo nunca se abrió en Excel, el
valor cacheado no existe y llega como ``None``. En ese caso el evaluador no
inventa el valor ni reprueba el criterio: informa que no pudo verificarlo. Un
falso "incorrecto" por falta de cache sería peor que un "no verificable", porque
acusaría al alumno de un error del archivo.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from openpyxl import load_workbook

# Geometría del ejercicio, tal como la describe la rúbrica. Si el ejercicio cambia,
# estos números cambian y las pruebas lo delatan: están acá y no dispersos.
HOJA = "Ventas"
PRIMERA_FILA_DATOS = 2
ULTIMA_FILA_DATOS = 41
COLUMNA_VENDEDOR = "A"
COLUMNA_MONTO = "C"
FILAS_RESULTADO = range(2, 7)  # E2:E6 y F2:F6
FILA_TOTAL = 7
COLUMNA_CRITERIO = "D"
COLUMNA_TOTAL = "E"
COLUMNA_COMISION = "F"
TASA_COMISION = 0.05
TOLERANCIA = 0.01

# Rangos que la fórmula debe usar, normalizados sin ``$`` para comparar.
RANGO_BUSQUEDA = f"{COLUMNA_VENDEDOR}{PRIMERA_FILA_DATOS}:{COLUMNA_VENDEDOR}{ULTIMA_FILA_DATOS}"
RANGO_SUMA = f"{COLUMNA_MONTO}{PRIMERA_FILA_DATOS}:{COLUMNA_MONTO}{ULTIMA_FILA_DATOS}"

DIAGNOSTICOS = {
    "correcto": "Los tres criterios se cumplen.",
    "formula_por_casualidad": "La fórmula da el valor correcto pero el rango no apunta a la tabla completa.",
    "error_de_referencia": "La fórmula existe pero el rango es incorrecto, y el valor no coincide.",
    "valor_pegado_a_mano": "El valor es correcto pero no hay fórmula que lo produzca.",
    "sin_formula_y_valor_incorrecto": "No hay fórmula y el valor tampoco coincide.",
    "valor_no_verificable": "Hay fórmulas pero el archivo no guardó el valor calculado: el valor no se pudo comprobar.",
    "sin_datos": "No se pudo leer la hoja del ejercicio en la entrega.",
}

# Los tres tipos de celda que la rúbrica trata distinto.
TOTAL_VENDEDOR = "total_vendedor"
COMISION = "comision"
TOTAL_GENERAL = "total_general"


class ErrorEntrega(ValueError):
    """La entrega no se puede evaluar: no es un .xlsx legible o le falta la hoja."""


@dataclass
class ResultadoCelda:
    """Resultado de los tres criterios en una celda de la zona de resultados."""

    celda: str
    formula: str | None
    valor: float | None
    esperado: float | None
    criterio_1_formula: bool
    criterio_2_valor: bool | None  # None = no verificable por falta de valor cacheado
    criterio_3_referencia: bool
    observaciones: list[str] = field(default_factory=list)


@dataclass
class Veredicto:
    """Veredicto completo de una entrega, con la evidencia que lo sostiene."""

    archivo: str
    celdas: list[ResultadoCelda]
    diagnostico: str
    observaciones: list[str] = field(default_factory=list)

    @property
    def cumple_formula(self) -> bool:
        return all(c.criterio_1_formula for c in self.celdas)

    @property
    def cumple_valor(self) -> bool:
        return all(c.criterio_2_valor is not False for c in self.celdas)

    @property
    def cumple_referencia(self) -> bool:
        return all(c.criterio_3_referencia for c in self.celdas)

    def como_diccionario(self) -> dict:
        """Estructura serializable, para la API y para el registro de la corrida."""

        return {
            "archivo": self.archivo,
            "diagnostico": self.diagnostico,
            "explicacion": DIAGNOSTICOS.get(self.diagnostico, ""),
            "criterios": {
                "1_formula": self.cumple_formula,
                "2_valor": self.cumple_valor,
                "3_referencia": self.cumple_referencia,
            },
            "celdas": [
                {
                    "celda": c.celda,
                    "formula": c.formula,
                    "valor": c.valor,
                    "esperado": c.esperado,
                    "criterio_1_formula": c.criterio_1_formula,
                    "criterio_2_valor": c.criterio_2_valor,
                    "criterio_3_referencia": c.criterio_3_referencia,
                    "observaciones": c.observaciones,
                }
                for c in self.celdas
            ],
            "observaciones": self.observaciones,
        }


def _normalizar_rango(texto: str) -> str:
    """Quita espacios, ``$`` y pasa a mayúsculas, para comparar rangos escritos distinto."""

    return texto.replace("$", "").replace(" ", "").upper()


def _rangos_de_formula(formula: str) -> set[str]:
    """Extrae los rangos (``A2:C41``) que aparecen en una fórmula."""

    import re

    patron = re.compile(r"\$?[A-Z]{1,3}\$?\d+:\$?[A-Z]{1,3}\$?\d+", re.IGNORECASE)
    return {_normalizar_rango(trozo) for trozo in patron.findall(formula)}


def _celdas_de_formula(formula: str) -> set[str]:
    """Extrae las referencias a celdas sueltas (``D2``, ``$D2``) de una fórmula."""

    import re

    patron = re.compile(r"(?<![A-Z0-9$])\$?([A-Z]{1,3})\$?(\d+)(?![\d:])", re.IGNORECASE)
    return {f"{letras.upper()}{numero}" for letras, numero in patron.findall(formula)}


def _leer_tabla(hoja) -> dict[str, float]:
    """Total real por vendedor, calculado desde la tabla de movimientos.

    Este es el equivalente en código de la corrección manual de la relatora: el
    valor esperado no se escribe a mano en una lista, se recalcula desde los datos
    de la propia entrega. Así una entrega con la tabla alterada no puede pasar el
    criterio de valor por haber "cuadrado" contra una lista fija.
    """

    totales: dict[str, float] = {}
    for fila in range(PRIMERA_FILA_DATOS, ULTIMA_FILA_DATOS + 1):
        vendedor = hoja[f"{COLUMNA_VENDEDOR}{fila}"].value
        monto = hoja[f"{COLUMNA_MONTO}{fila}"].value
        if vendedor is None or monto is None:
            continue
        if not isinstance(monto, (int, float)):
            raise ErrorEntrega(
                f"El monto de la fila {fila} no es un número ({monto!r}): "
                "la entrega tiene la tabla de datos alterada."
            )
        clave = str(vendedor).strip()
        totales[clave] = totales.get(clave, 0.0) + float(monto)
    return totales


def _comprobar_valor(valor: float | None, esperado: float) -> bool | None:
    """Compara el valor con el esperado. ``None`` si no hay valor que comparar."""

    if valor is None:
        return None
    if isinstance(valor, str):
        # Una celda de resultado con texto tampoco es un valor correcto.
        return False
    return abs(float(valor) - esperado) <= TOLERANCIA


def _evaluar_celda(
    hoja_formulas,
    hoja_valores,
    celda: str,
    esperado: float,
    tipo: str = TOTAL_VENDEDOR,
    fila_criterio: int | None = None,
) -> ResultadoCelda:
    """Aplica los tres criterios de la rúbrica a una celda de resultado."""

    crudo = hoja_formulas[celda].value
    formula = crudo if isinstance(crudo, str) and crudo.startswith("=") else None
    valor = hoja_valores[celda].value
    observaciones: list[str] = []

    criterio_1 = formula is not None
    criterio_2 = _comprobar_valor(valor if isinstance(valor, (int, float)) else None, esperado)

    if not criterio_1 and isinstance(crudo, (int, float)):
        observaciones.append("la celda contiene un número escrito, no una fórmula")
    if criterio_1 and criterio_2 is None:
        observaciones.append(
            "la fórmula no tiene valor calculado guardado: no se puede verificar el valor"
        )

    criterio_3 = False
    if formula is None:
        # Sin fórmula no hay referencia que revisar. El criterio se marca incumplido
        # y el diagnóstico final lo explica: no se puede decir que la referencia
        # esté bien en una celda que no referencia nada.
        observaciones.append("sin fórmula no hay referencia que evaluar")
    else:
        criterio_3 = _referencia_correcta(formula, tipo, fila_criterio, observaciones)

    return ResultadoCelda(
        celda=celda,
        formula=formula,
        valor=valor if isinstance(valor, (int, float)) else None,
        esperado=esperado,
        criterio_1_formula=criterio_1,
        criterio_2_valor=criterio_2,
        criterio_3_referencia=criterio_3,
        observaciones=observaciones,
    )


def _referencia_correcta(
    formula: str,
    tipo: str,
    fila_criterio: int | None,
    observaciones: list[str],
) -> bool:
    """Revisa que la fórmula apunte al rango y a la celda que corresponden.

    Las tres celdas de resultado no se referencian igual, y tratarlas con la misma
    regla produce falsos negativos: el total general no tiene por qué usar la tabla
    de movimientos —de hecho es mejor que no lo haga— y la comisión solo necesita
    el total de su propia fila.
    """

    if tipo == COMISION:
        # La comisión debe tomar el total de su propia fila, sin $ en la fila.
        esperada = f"{COLUMNA_TOTAL}{fila_criterio}"
        if esperada in _celdas_de_formula(formula):
            return True
        observaciones.append(f"la comisión no toma {esperada} de su propia fila")
        return False

    if tipo == TOTAL_GENERAL:
        # El total general debe sumar la columna de totales (E2:E6), no la tabla.
        rango_totales = f"{COLUMNA_TOTAL}{FILAS_RESULTADO.start}:{COLUMNA_TOTAL}{FILAS_RESULTADO.stop - 1}"
        if rango_totales in _rangos_de_formula(formula):
            return True
        observaciones.append(f"el total general no suma el rango {rango_totales}")
        return False

    rangos = _rangos_de_formula(formula)
    faltantes = []
    if RANGO_BUSQUEDA not in rangos:
        faltantes.append(RANGO_BUSQUEDA)
    if RANGO_SUMA not in rangos:
        faltantes.append(RANGO_SUMA)
    if faltantes:
        observaciones.append("la fórmula no usa el rango completo: falta " + ", ".join(faltantes))
        return False

    # El criterio tiene que ser la celda de la misma fila en la columna D.
    esperado_criterio = f"{COLUMNA_CRITERIO}{fila_criterio}"
    if esperado_criterio not in _celdas_de_formula(formula):
        observaciones.append(
            f"el criterio no apunta a {esperado_criterio} de su propia fila"
        )
        return False

    return True


def evaluar_entrega(ruta: str | Path) -> Veredicto:
    """Evalúa una entrega del ejercicio y devuelve el veredicto con su evidencia.

    Raises:
        ErrorEntrega: si el archivo no es un ``.xlsx`` legible o le falta la hoja
            del ejercicio.
    """

    ruta = Path(ruta)
    if ruta.suffix.lower() != ".xlsx":
        raise ErrorEntrega(f"La entrega debe ser un archivo .xlsx, no {ruta.suffix!r}")
    if not ruta.exists():
        raise ErrorEntrega(f"No existe la entrega: {ruta}")

    try:
        hoja_formulas = load_workbook(ruta, data_only=False)[HOJA]
    except KeyError as error:
        raise ErrorEntrega(f"La entrega no tiene la hoja {HOJA!r}") from error
    except Exception as error:  # archivo corrupto o formato que openpyxl no lee
        raise ErrorEntrega(f"No se pudo abrir la entrega {ruta.name}: {error}") from error

    hoja_valores = load_workbook(ruta, data_only=True)[HOJA]
    totales = _leer_tabla(hoja_formulas)

    celdas: list[ResultadoCelda] = []
    observaciones: list[str] = []

    for fila in FILAS_RESULTADO:
        vendedor = hoja_formulas[f"{COLUMNA_CRITERIO}{fila}"].value
        if vendedor is None:
            observaciones.append(f"la fila {fila} no trae vendedor en {COLUMNA_CRITERIO}")
            continue
        esperado = totales.get(str(vendedor).strip())
        if esperado is None:
            observaciones.append(
                f"{vendedor!r} aparece en la zona de resultados pero no en la tabla de movimientos"
            )
            esperado = 0.0

        celdas.append(
            _evaluar_celda(
                hoja_formulas,
                hoja_valores,
                f"{COLUMNA_TOTAL}{fila}",
                esperado,
                fila_criterio=fila,
            )
        )
        celdas.append(
            _evaluar_celda(
                hoja_formulas,
                hoja_valores,
                f"{COLUMNA_COMISION}{fila}",
                round(esperado * TASA_COMISION, 2),
                tipo=COMISION,
                fila_criterio=fila,
            )
        )

    total_real = sum(totales.values())
    celdas.append(
        _evaluar_celda(
            hoja_formulas,
            hoja_valores,
            f"{COLUMNA_TOTAL}{FILA_TOTAL}",
            round(total_real, 2),
            tipo=TOTAL_GENERAL,
            fila_criterio=None,
        )
    )

    veredicto = Veredicto(archivo=ruta.name, celdas=celdas, diagnostico="correcto")
    veredicto.diagnostico = _diagnosticar(veredicto)
    veredicto.observaciones = observaciones
    return veredicto


def _diagnosticar(veredicto: Veredicto) -> str:
    """Traduce el resultado de los criterios al diagnóstico de la rúbrica."""

    if any(c.criterio_2_valor is None for c in veredicto.celdas):
        # Falta el valor cacheado en alguna celda: no se puede concluir.
        return "valor_no_verificable"

    con_formula = all(c.criterio_1_formula for c in veredicto.celdas)
    valor_ok = all(c.criterio_2_valor for c in veredicto.celdas)
    referencia_ok = all(c.criterio_3_referencia for c in veredicto.celdas)

    if con_formula and valor_ok and referencia_ok:
        return "correcto"
    if con_formula and valor_ok and not referencia_ok:
        return "formula_por_casualidad"
    if con_formula and not valor_ok:
        return "error_de_referencia"
    if not con_formula and valor_ok:
        return "valor_pegado_a_mano"
    return "sin_formula_y_valor_incorrecto"


def resumir_para_prompt(veredicto: Veredicto) -> str:
    """Convierte el veredicto en el bloque que recibe el prompt de retroalimentación.

    Se escribe en texto plano y no en JSON porque el veredicto viaja dentro de un
    prompt: un JSON anidado invita al modelo a "interpretar" los campos, y lo que
    se quiere es que los repita.
    """

    lineas = [
        f"Entrega: {veredicto.archivo}",
        f"Diagnóstico: {veredicto.diagnostico} — {DIAGNOSTICOS.get(veredicto.diagnostico, '')}",
        f"Criterio 1 (hay fórmula): {'cumple' if veredicto.cumple_formula else 'no cumple'}",
        f"Criterio 2 (valor correcto): {'cumple' if veredicto.cumple_valor else 'no cumple'}",
        f"Criterio 3 (referencia correcta): {'cumple' if veredicto.cumple_referencia else 'no cumple'}",
    ]
    for celda in veredicto.celdas:
        if celda.observaciones:
            lineas.append(f"- {celda.celda}: " + "; ".join(celda.observaciones))
    for observacion in veredicto.observaciones:
        lineas.append(f"- general: {observacion}")
    return "\n".join(lineas)
