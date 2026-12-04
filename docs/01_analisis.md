# 1. Análisis del Problema

## 1.1. Justificación de la elección del caso

Elegimos el proceso de matrícula de la **I.E. José Olaya** (La Esperanza, Trujillo) porque cada año la institución debe registrar los datos de sus estudiantes y apoderados, asignarlos a un grado y una sección, y consultarlos después con rapidez. Hoy ese registro es manual: la información queda dispersa en cuadernos y es propensa a errores y duplicados.

## 1.2. Situación problemática

* Dificultad para localizar rápidamente la matrícula de un estudiante.
* Errores al escribir datos (DNI incompleto, grado o sección equivocados).
* Riesgo de registrar dos veces al mismo estudiante.
* Demora para listar a los estudiantes por grado, sección o nombre.
* No se sabe con facilidad cuántas vacantes quedan en cada aula.
* Cuando un alumno se retira, tachar la ficha borra su historia.
* Riesgo de deterioro o pérdida de los cuadernos físicos.

## 1.3. Problema central

> La I.E. José Olaya requiere una forma organizada de **registrar, validar, buscar, ordenar y almacenar** los datos de las matrículas, con el fin de reducir errores y facilitar la gestión y consulta de cada estudiante matriculado.

## 1.4. Matriz de Entradas, Procesos y Salidas

| Entradas | Procesos | Salidas |
| :--- | :--- | :--- |
| Nombres y apellidos del estudiante | Recibir los datos del estudiante y su apoderado; normalizar el nombre | Código de matrícula (`MAT-0001`, `MAT-0002`…) |
| DNI (8 dígitos) | Validar nombre, DNI, grado, sección y apoderado; evitar DNI repetido | Mensaje de confirmación o de error |
| Grado (1 a 5) y sección (A a E) | Verificar vacantes del aula; generar código correlativo y fecha | Registro almacenado en `sistema_matriculas_olaya.txt` (+ respaldo `.bak`) |
| Nombre del apoderado | Guardar el registro en el archivo de texto | Resultado de la búsqueda (por código o por DNI) |
| Opción del menú; código o DNI a buscar | Buscar y ordenar la lista (por código, nombre o aula) | Listado ordenado de matrículas |
| Código y nuevos datos | Modificar o anular una matrícula (sin borrarla) | Matrícula actualizada o marcada `ANULADA` |
| Código de matrícula | Contar alumnos por aula; generar constancia | Reporte de vacantes y constancia `.txt` |

## 1.5. Principios de ingeniería aplicados

| Principio | Cómo se aplica |
| :--- | :--- |
| **Modularidad** | Cada tarea es una función independiente (validar, generar código, guardar, buscar, ordenar, anular…). |
| **Abstracción** | El menú solo llama funciones; no sabe cómo se guarda u ordena internamente. |
| **Fiabilidad** | Los datos se validan antes de aceptarse; un registro inválido nunca llega al archivo. |
| **Trazabilidad** | Código único, fecha de registro y anulación sin borrado: ningún código se reutiliza. |
| **Persistencia e integridad** | Se guarda después de cada cambio, con respaldo `.bak` automático. |
| **Costo-beneficio** | Python gratuito y sin librerías externas en lugar de contratar un software. |

## 1.6. Práctica de campo

### Bitácora de observación (oficina de matrícula)

| N.° | Fecha y hora | Paso observado | Descripción | Tiempo |
| :---: | :--- | :--- | :--- | :---: |
| 1 | 15/10/2026 – 09:30 | Recepción del apoderado y estudiante | Se solicita el DNI y se verifican requisitos previos | 10 min |
| 2 | 15/10/2026 – 09:40 | Registro de datos | Se anotan a mano los datos del alumno y apoderado en un cuaderno | 15 min |
| 3 | 15/10/2026 – 09:55 | Asignación de grado y sección | Se verifica la sección y el historial académico | 5 min |
| 4 | 15/10/2026 – 10:00 | Entrega de constancia | Se entrega un cargo firmado al apoderado | 5 min |

### Entrevista al responsable del área

| Pregunta | Respuesta |
| :--- | :--- |
| ¿Qué datos se piden? | Nombres, DNI de 8 dígitos, grado (1.º a 5.º), sección y datos del apoderado. |
| ¿Dónde se guardan? | En cuadernos físicos archivados en la dirección. |
| ¿Cuánto demora? | Entre 10 y 15 minutos por alumno. |
| ¿Problemas frecuentes? | Tachones, errores en el DNI, registros duplicados y demora al buscar fichas. |
| ¿Cómo buscan una matrícula? | Revisando hoja por hoja, por fecha o grado. |

> Cada paso observado tiene su función en el sistema: la constancia del paso 4 ahora la genera `generar_constancia()`, y la verificación de sección del paso 3 la hace el control de vacantes.

## 1.7. Comparación de alternativas

| Criterio | Alt. 1: Python simple | **Alt. 2: Python modular** ✅ | Alt. 3: Tercerizar |
| :--- | :--- | :--- | :--- |
| Validación | Condiciones sueltas en el menú | Función reutilizable | Depende del contrato |
| Búsqueda | Código repetido en cada opción | Funciones por código y DNI | Depende del sistema |
| Mantenimiento | Complejo: todo mezclado | Fácil por la modularidad | Depende del proveedor |
| Costo | Recursos propios | Recursos propios | Pagos recurrentes |
| Control del código | Total, pero desordenado | Total y organizado | Limitado |
| Viabilidad en el curso | Alta | Alta | Baja |

**Elegimos la alternativa 2** porque permite un prototipo funcional con recursos propios, aplica los contenidos del curso y es fácil de mantener y ampliar (la versión 2.0 agregó seis funciones nuevas sin tocar la lógica de las anteriores).
