"""Paquete de módulos de apoyo del Mentor.

Qué vive acá
------------
Lógica de dominio que no es HTTP y que se prueba sin levantar el servicio. Hoy:

- ``evaluador``: corrige una entrega del ejercicio contra la rúbrica del curso.

Por qué un paquete y no módulos sueltos en la raíz
--------------------------------------------------
La capa HTTP importa estos módulos con rutas absolutas (``from src.evaluador
import ...``). Con módulos sueltos en la raíz, el import funciona solo si el
proceso arranca desde la raíz del proyecto, y eso deja de ser cierto dentro del
contenedor o bajo ``pytest``. El paquete hace que el import no dependa del
directorio desde donde se ejecute.
"""
