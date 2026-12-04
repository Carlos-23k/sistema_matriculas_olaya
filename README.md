<div align="center">

# 🏫 Sistema de Matrículas Digital
### I.E. José Olaya · La Esperanza, Trujillo

**Del cuaderno de registro a un sistema en Python que valida, busca, ordena y guarda cada matrícula.**

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![Pruebas](https://img.shields.io/badge/pruebas-27%2F27%20superadas-2EA44F)
![Versión](https://img.shields.io/badge/versi%C3%B3n-2.0-0F766E)
![Dependencias](https://img.shields.io/badge/dependencias-ninguna-lightgrey)

*Fundamentos de Programación · Universidad Privada del Norte · 2026*

</div>

---

## 📌 El problema

En la oficina de matrícula de la I.E. José Olaya los datos de cada estudiante se **anotan a mano en cuadernos físicos**. En la visita de campo observamos que:

| Lo que vimos | Consecuencia |
| :--- | :--- |
| ⏱️ 10 a 15 minutos por alumno | Colas largas en temporada de matrícula |
| ✏️ Tachones y DNI mal escritos | Datos poco confiables |
| 📑 Fichas duplicadas | Un mismo alumno registrado dos veces |
| 🔍 Búsqueda hoja por hoja | Demora para dar información a los padres |

## 💡 Nuestra solución

Un programa de consola **modular** en Python, sin librerías externas, que guarda todo en un archivo de texto.

| Función | Qué hace |
| :--- | :--- |
| ✅ **Registro validado** | Nombre solo con letras, DNI de 8 dígitos, grado 1–5, sección A–E, sin DNI repetido |
| 🔢 **Código correlativo** | `MAT-0001`, `MAT-0002`… con fecha de matrícula |
| 🔍 **Búsqueda** | Por código (sin importar mayúsculas) o por DNI |
| 🗂️ **Listados ordenados** | Por código, por nombre o por aula, con **ordenamiento por inserción** hecho a mano |
| 🆕 **Control de vacantes** | Cupo de 30 alumnos por sección; rechaza el registro si el aula está llena |
| 🆕 **Modificar matrícula** | Cambia grado, sección o apoderado sin perder las validaciones |
| 🆕 **Anular sin borrar** | La matrícula queda como `ANULADA` y su código **nunca** se reutiliza (trazabilidad) |
| 🆕 **Reporte de vacantes** | Ocupación de cada aula con barras en la consola |
| 🆕 **Constancia de matrícula** | Genera `constancias/MAT-XXXX.txt` lista para imprimir y firmar |
| 🆕 **Respaldo automático** | Antes de cada guardado copia el archivo a `.bak` |

## 🖥️ Así se ve

```text
╔══════════════════════════════════════════╗
║ SISTEMA DE MATRÍCULAS · I.E. JOSÉ OLAYA  ║
╚══════════════════════════════════════════╝
  ── VACANTES POR AULA (cupo 30) ──
  AULA   OCUPACIÓN                MATRIC.  VACANTES
  1°C    █░░░░░░░░░░░░░░░░░░░      1       29
  3°A    ███████████████░░░░░     23        7
  4°B    ████████████████████     30        0
```

## 🚀 Cómo ejecutarlo

Requiere **Python 3.8 o superior**. No hay nada que instalar.

```bash
git clone https://github.com/Carlos-23k/sistema_matriculas_olaya.git
cd sistema_matriculas_olaya
python matriculas.py      # abre el menú
python pruebas.py         # ejecuta las 27 pruebas
```

> Si los colores se ven como símbolos raros en tu terminal, ejecútalo con la variable `NO_COLOR=1`.

## 📁 Estructura del repositorio

```text
sistema_matriculas_olaya/
├── matriculas.py                 # programa principal (menú + 27 funciones)
├── pruebas.py                    # 27 casos de prueba automatizados
├── docs/
│   ├── 01_analisis.md            # problema, campo, matriz E-P-S, alternativas
│   └── 02_diseno.md              # diagrama de flujo, pseudocódigo y módulos
├── sistema_matriculas_olaya.txt  # datos (se crea al registrar)
└── constancias/                  # constancias generadas
```

## 🧪 Pruebas

`pruebas.py` usa un archivo temporal, así **nunca toca los datos reales**, e informa cada caso por separado:

```text
  · Registro y validación
   1. Registro válido genera MAT-0001                  ✔ PASA
   9. DNI duplicado es rechazado                       ✔ PASA
  · Nuevas funciones (v2.0)
  22. El código anulado no se reutiliza (MAT-0004)     ✔ PASA
  23. Aula con 30 alumnos: sin vacantes                ✔ PASA

  Resultado: 27 de 27 pruebas superadas
```

| Grupo | Casos |
| :--- | :---: |
| Registro y validación | 1 – 10 |
| Búsqueda y ordenamiento | 11 – 14 |
| Persistencia | 15 – 16 |
| Nuevas funciones v2.0 | 17 – 27 |

## 🧠 Lo que aprendimos fuera de clase

- **Expresiones regulares** (`re.fullmatch`) para validar DNI y nombres.
- **Formato en f-strings** (`{numero:04d}`) para los códigos `MAT-0001`.
- **`dict(zip(...))`** para convertir cada línea del archivo en un diccionario.
- El error del **argumento por defecto** (`ruta=RUTA` se evalúa al definir la función): lo encontraron las pruebas y lo corregimos con `ruta=None`.
- **Borrado lógico**: anular en lugar de eliminar para no perder la historia.

## ⚖️ Ética y datos personales

El sistema guarda datos de **menores de edad**. Siguiendo la **Ley N.º 29733** de Protección de Datos Personales, pedimos solo los datos necesarios, validamos para evitar errores que afecten la vacante de un alumno y recomendamos restringir el acceso al equipo y al archivo. El sistema **apoya** al personal de la oficina; no reemplaza la atención presencial.

## 🗺️ Historial de versiones

| Versión | Cambios |
| :--- | :--- |
| **1.0** | Registro, validación, código correlativo, búsqueda, ordenamiento y persistencia · 16 pruebas |
| **2.0** | Vacantes por aula, modificar, anular sin borrar, reporte, constancia, respaldo `.bak`, listado por aula, nombres normalizados, compatibilidad con archivos v1.0 · 27 pruebas |
| *Futuro* | Cifrado de datos, usuarios con contraseña, base de datos |

## 👥 Equipo

| Integrante | Código |
| :--- | :--- |
| Carlos David Ramirez Robles | N00524117 |
| Franco Mateo Valdiviezo Lavado | N00494101 |
| Fredy Andres Rodriguez Medina | N00552014 |

**Docente:** Anthony Hans Delgado Chavarri
