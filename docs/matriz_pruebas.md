# Matriz de Pruebas

Fecha: 2026-12-14
Huella de la matriz: 5ad73876897e
Escenarios: 5 de 5 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | consulta con cita del material y sin entregar solucion | `POST /consulta {"pregunta": "¿qué va con signo de dólar?"}` | 200; contiene '02_formulas_y_referencias.md'; contiene '"entregado_con_solucion":false' | RF-01, RF-02, CA-01, CA-02 | PASA |  |
| MP-02 | invalido | cuerpo sin el campo pregunta | `POST /consulta {}` | 422; contiene 'formato_invalido' | RF-01 | PASA |  |
| MP-03 | borde | pregunta de 501 caracteres, uno sobre el limite | `POST /consulta {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422; contiene '500' | RF-01 | PASA |  |
| MP-04 | valido | entrega sin aprobacion de la relatora | `POST /evaluar [archivo tests/fixtures/entrega_pegada_a_ma...` | 200; contiene 'valor_pegado_a_mano'; contiene '"aprobada":false' | RF-03, RF-04, CA-04, CA-05 | PASA |  |
| MP-05 | invalido | pregunta hecha solo de espacios | `POST /consulta {"pregunta": "     "}` | 422; contiene 'formato_invalido' | RF-01 | PASA |  |
