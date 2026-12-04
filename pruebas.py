"""
Pruebas automatizadas del Sistema de Matrículas - I.E. José Olaya
Ejecutar con:  python pruebas.py

Usa archivos temporales, así nunca toca los datos reales.
Cada caso se informa por separado: si uno falla, los demás igual se ejecutan.
"""

import os
import matriculas as sm
from matriculas import (validar_datos, registrar_matricula, buscar_por_codigo,
                        buscar_por_dni, ordenar_por, cargar_matriculas,
                        guardar_matriculas, modificar_matricula, anular_matricula,
                        reporte_vacantes, generar_constancia, VERDE, ROJO, NEGRITA, RESET)

RUTA_TEST = "test_matriculas.txt"
CARPETA_TEST = "test_constancias"
resultados = []   # lista de (numero, descripcion, paso)


def caso(numero, descripcion, condicion):
    """Registra el resultado de un caso de prueba y lo muestra."""
    resultados.append((numero, descripcion, condicion))
    marca = f"{VERDE}✔ PASA{RESET}" if condicion else f"{ROJO}✘ FALLA{RESET}"
    print(f"  {numero:>2}. {descripcion:<48} {marca}")


def limpiar():
    for archivo in [RUTA_TEST, RUTA_TEST + ".bak"]:
        if os.path.exists(archivo):
            os.remove(archivo)
    if os.path.exists(CARPETA_TEST):
        for nombre in os.listdir(CARPETA_TEST):
            os.remove(os.path.join(CARPETA_TEST, nombre))
        os.rmdir(CARPETA_TEST)


def invalido(**cambios):
    """Datos válidos de base, con algún campo cambiado para probar el rechazo."""
    base = {"nombres": "Test Prueba", "dni": "99999999", "grado": "1",
            "seccion": "A", "apoderado": "Padre Prueba"}
    base.update(cambios)
    return base


def ejecutar_pruebas():
    limpiar()
    lista = []
    print(f"\n{NEGRITA}  PRUEBAS DEL SISTEMA DE MATRÍCULAS v2.0{RESET}\n")

    print(f"{NEGRITA}  · Registro y validación{RESET}")
    ok, msg = registrar_matricula(lista, {"nombres": "Ana Torres", "dni": "45678912", "grado": "3",
                                          "seccion": "A", "apoderado": "Daniel Sanchez"}, RUTA_TEST)
    caso(1, "Registro válido genera MAT-0001", ok and lista[0]["codigo"] == "MAT-0001")

    ok, msg = registrar_matricula(lista, {"nombres": "Luis Perez", "dni": "12345678", "grado": "1",
                                          "seccion": "b", "apoderado": "Julia Andrade"}, RUTA_TEST)
    caso(2, "Código correlativo MAT-0002", ok and lista[1]["codigo"] == "MAT-0002")
    caso(3, "Sección 'b' se guarda como 'B'", lista[1]["seccion"] == "B")
    caso(4, "DNI muy corto (123) es rechazado", not validar_datos(invalido(dni="123"), lista)[0])
    caso(5, "DNI con letras (1234567a) es rechazado", not validar_datos(invalido(dni="1234567a"), lista)[0])
    caso(6, "Nombre con solo espacios es rechazado", not validar_datos(invalido(nombres="   "), lista)[0])
    caso(7, "Grado 9 es rechazado", not validar_datos(invalido(grado="9"), lista)[0])
    caso(8, "Sección Z es rechazada", not validar_datos(invalido(seccion="Z"), lista)[0])
    ok, _ = registrar_matricula(lista, invalido(dni="45678912"), RUTA_TEST)
    caso(9, "DNI duplicado es rechazado", not ok)
    caso(10, "La lista sigue con 2 registros tras rechazos", len(lista) == 2)

    print(f"\n{NEGRITA}  · Búsqueda y ordenamiento{RESET}")
    r = buscar_por_codigo(lista, "mat-0002")
    caso(11, "Buscar 'mat-0002' (minúscula) -> Luis Perez", r is not None and r["nombres"] == "Luis Perez")
    r = buscar_por_dni(lista, "45678912")
    caso(12, "Buscar DNI 45678912 -> MAT-0001", r is not None and r["codigo"] == "MAT-0001")
    caso(13, "Código inexistente MAT-9999 -> None", buscar_por_codigo(lista, "MAT-9999") is None)
    ordenada = ordenar_por(lista, "nombres")
    caso(14, "Ordenar por nombre: Ana antes que Luis", ordenada[0]["nombres"] == "Ana Torres")

    print(f"\n{NEGRITA}  · Persistencia{RESET}")
    guardar_matriculas(lista, RUTA_TEST)
    cargadas = cargar_matriculas(RUTA_TEST)
    caso(15, "Guardar y cargar conserva 2 registros", len(cargadas) == 2)
    caso(16, "El registro cargado es idéntico al guardado", cargadas[0] == lista[0])

    print(f"\n{NEGRITA}  · Nuevas funciones (v2.0){RESET}")
    ok, _ = registrar_matricula(lista, {"nombres": "  maría   GÓMEZ  ríos ", "dni": "45612378",
                                        "grado": "4", "seccion": "A", "apoderado": "jorge gómez"}, RUTA_TEST)
    caso(17, "Nombre se normaliza a 'María Gómez Ríos'", ok and lista[2]["nombres"] == "María Gómez Ríos")

    ok, _ = modificar_matricula(lista, "MAT-0002", {"seccion": "c", "apoderado": "Rosa Perez"}, RUTA_TEST)
    caso(18, "Modificar sección y apoderado de MAT-0002", ok and lista[1]["seccion"] == "C"
         and lista[1]["apoderado"] == "Rosa Perez")
    ok, _ = modificar_matricula(lista, "MAT-0002", {"grado": "8"}, RUTA_TEST)
    caso(19, "Modificar a un grado inválido es rechazado", not ok and lista[1]["grado"] == "1")

    ok, _ = anular_matricula(lista, "MAT-0003", RUTA_TEST)
    caso(20, "Anular marca el estado sin borrar el registro", ok and len(lista) == 3
         and lista[2]["estado"] == "ANULADA")
    ok, _ = registrar_matricula(lista, {"nombres": "Maria Gomez Rios", "dni": "45612378", "grado": "4",
                                        "seccion": "B", "apoderado": "Jorge Gomez"}, RUTA_TEST)
    caso(21, "Tras anular: mismo DNI se re-matricula", ok)
    caso(22, "El código anulado no se reutiliza (MAT-0004)", lista[-1]["codigo"] == "MAT-0004")

    aula_llena = []
    for i in range(sm.CUPO_POR_SECCION):
        aula_llena.append({"codigo": f"MAT-{i + 1:04d}", "nombres": "Alumno", "dni": f"{i:08d}",
                           "grado": "2", "seccion": "D", "apoderado": "Padre", "fecha": "", "estado": "ACTIVA"})
    ok, msg = validar_datos(invalido(grado="2", seccion="D"), aula_llena)
    caso(23, f"Aula con {sm.CUPO_POR_SECCION} alumnos: sin vacantes", not ok and "vacantes" in msg)

    filas = reporte_vacantes(lista)
    caso(24, "Reporte cuenta solo matrículas activas", (("4", "A", 1, sm.CUPO_POR_SECCION - 1) not in filas)
         and ("3", "A", 1, sm.CUPO_POR_SECCION - 1) in filas)

    ruta = generar_constancia(lista[0], CARPETA_TEST)
    with open(ruta, encoding="utf-8") as f:
        texto = f.read()
    caso(25, "Constancia .txt con código y DNI", "MAT-0001" in texto and "45678912" in texto)

    with open(RUTA_TEST, "w", encoding="utf-8") as f:   # simula un archivo de la v1.0
        f.write("MAT-0001|Ana Torres|45678912|3|A|Daniel Sanchez|2026-10-24\n")
    antiguas = cargar_matriculas(RUTA_TEST)
    caso(26, "Lee archivos antiguos de 7 campos", len(antiguas) == 1 and antiguas[0]["estado"] == "ACTIVA")

    guardar_matriculas(antiguas, RUTA_TEST)
    caso(27, "Al guardar se crea el respaldo .bak", os.path.exists(RUTA_TEST + ".bak"))

    limpiar()
    pasaron = sum(1 for _, _, p in resultados if p)
    total = len(resultados)
    color = VERDE if pasaron == total else ROJO
    print(f"\n  {color}{NEGRITA}Resultado: {pasaron} de {total} pruebas superadas{RESET}\n")
    return pasaron == total


if __name__ == "__main__":
    ejecutar_pruebas()
