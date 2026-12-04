# 2. Diseño del Algoritmo

El sistema se organiza en un **menú principal** que llama a funciones independientes. Cada función hace una sola tarea, así el código se puede probar y ampliar por partes.

## 2.1. Diagrama de flujo

```mermaid
flowchart TD
    A([INICIO]) --> B[Cargar matrículas desde<br/>sistema_matriculas_olaya.txt]
    B --> C[/Mostrar menú y leer opción/]
    C -->|1| R[Pedir datos]
    R --> V{¿Datos válidos<br/>y hay vacante?}
    V -->|No| E[Mostrar error]
    V -->|Sí| G[Generar código MAT-XXXX<br/>y fecha]
    G --> S[Respaldo .bak y<br/>guardar en archivo]
    C -->|2 / 3| BU[Búsqueda lineal<br/>por código o DNI]
    C -->|4 / 5 / 6| O[Ordenar por inserción<br/>código · nombre · aula]
    C -->|7| M[Modificar grado,<br/>sección o apoderado]
    C -->|8| AN[Anular: estado = ANULADA]
    C -->|9| RP[Reporte de vacantes]
    C -->|10| CO[Generar constancia .txt]
    M --> S
    AN --> S
    E --> C
    S --> C
    BU --> C
    O --> C
    RP --> C
    CO --> C
    C -->|0| F([FIN])
```

## 2.2. Pseudocódigo

```text
INICIO
  matriculas = cargar_matriculas("sistema_matriculas_olaya.txt")

  REPETIR
    MOSTRAR menú (1 registrar, 2 buscar código, 3 buscar DNI,
                  4 listar código, 5 listar nombre, 6 listar aula,
                  7 modificar, 8 anular, 9 vacantes, 10 constancia, 0 salir)
    LEER opcion

    SEGUN opcion:
      "1":
        datos = pedir_datos()
        SI validar_datos(datos, matriculas) ENTONCES      // incluye DNI repetido y vacantes
          datos.nombres = formatear_nombre(datos.nombres)
          datos.codigo  = generar_codigo(matriculas)
          datos.fecha   = fecha_actual()
          datos.estado  = "ACTIVA"
          matriculas.agregar(datos)
          guardar_matriculas(matriculas)                  // crea respaldo .bak antes
          MOSTRAR "Matrícula registrada"
        SINO
          MOSTRAR mensaje_de_error

      "2": r = buscar_por_codigo(matriculas, LEER codigo);  MOSTRAR r o "No encontrado"
      "3": r = buscar_por_dni(matriculas, LEER dni);        MOSTRAR r o "No encontrado"
      "4": listar_ordenado(matriculas, "codigo")
      "5": listar_ordenado(matriculas, "nombres")
      "6": listar_ordenado(matriculas, "aula")

      "7":
        LEER codigo, nuevos grado / sección / apoderado
        modificar_matricula(matriculas, codigo, cambios)  // vuelve a validar

      "8":
        LEER codigo
        SI el usuario confirma ENTONCES
          anular_matricula(matriculas, codigo)            // no se borra, cambia el estado

      "9":  mostrar_reporte(matriculas)
      "10": generar_constancia(buscar_por_codigo(matriculas, LEER codigo))
      "0":  MOSTRAR "Hasta luego."
      DE LO CONTRARIO: MOSTRAR "Opción inválida."
  HASTA opcion == "0"
FIN
```

### Ordenamiento por inserción (sin `sorted`)

```text
FUNCION ordenar_por(lista, campo)
  copia = lista[:]
  PARA i DESDE 1 HASTA longitud(copia) - 1
    actual = copia[i]
    j = i - 1
    MIENTRAS j >= 0 Y clave(copia[j]) > clave(actual)
      copia[j + 1] = copia[j]
      j = j - 1
    copia[j + 1] = actual
  DEVOLVER copia
```

## 2.3. Organización funcional (módulos)

| Módulo | Función | Responsabilidad | Salida |
| :--- | :--- | :--- | :--- |
| Persistencia | `cargar_matriculas(ruta)` | Lee el archivo (acepta el formato antiguo de 7 campos) | Lista de diccionarios |
| | `crear_respaldo(ruta)` 🆕 | Copia el archivo a `.bak` | `True` / `False` |
| | `guardar_matriculas(lista, ruta)` | Respaldo + reescritura del archivo | Archivo actualizado |
| Validación | `formatear_nombre(texto)` 🆕 | Quita espacios extra y capitaliza | Texto |
| | `contar_en_aula(lista, g, s)` 🆕 | Cuenta matrículas activas del aula | Número |
| | `validar_datos(datos, lista)` | Nombre, DNI, grado, sección, apoderado, duplicado y vacantes | `(True, "")` o `(False, msg)` |
| | `generar_codigo(lista)` | Siguiente código correlativo | `MAT-0001`… |
| Registro | `pedir_datos()` | Lee los datos por teclado | Diccionario |
| | `registrar_matricula(lista)` | Valida, genera código y guarda | `(ok, mensaje)` |
| | `modificar_matricula(lista, cod, cambios)` 🆕 | Cambia grado, sección o apoderado | `(ok, mensaje)` |
| | `anular_matricula(lista, cod)` 🆕 | Marca como `ANULADA` sin borrar | `(ok, mensaje)` |
| Búsqueda | `buscar_por_codigo(lista, cod)` | Búsqueda lineal | Registro o `None` |
| | `buscar_por_dni(lista, dni)` | Búsqueda lineal (prioriza la activa) | Registro o `None` |
| Ordenamiento | `ordenar_por(lista, campo)` | Inserción por código, nombre o aula | Copia ordenada |
| Reportes | `reporte_vacantes(lista)` 🆕 | Matriculados y vacantes por aula | Lista de filas |
| | `generar_constancia(m)` 🆕 | Crea `constancias/MAT-XXXX.txt` | Ruta del archivo |
| Interfaz | `mostrar`, `listar_ordenado`, `mostrar_reporte`, `menu` | Presentación en consola | Texto en pantalla |
