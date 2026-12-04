"""
Sistema de Matrículas Digital - I.E. José Olaya (La Esperanza, Trujillo)
Fundamentos de Programación - Universidad Privada del Norte, 2026

Versión 2.0
  - Registro, validación, búsqueda y ordenamiento (versión 1.0)
  - NUEVO: control de vacantes por sección
  - NUEVO: modificación de matrículas
  - NUEVO: anulación (sin borrar el registro, para mantener la trazabilidad)
  - NUEVO: reporte de vacantes por aula con barras en consola
  - NUEVO: constancia de matrícula en archivo .txt
  - NUEVO: respaldo automático (.bak) antes de cada guardado
"""

import os
import re
from datetime import datetime

# ------------------------------------------------------------------
# CONFIGURACIÓN
# ------------------------------------------------------------------
RUTA = "sistema_matriculas_olaya.txt"
CARPETA_CONSTANCIAS = "constancias"
CAMPOS = ["codigo", "nombres", "dni", "grado", "seccion", "apoderado", "fecha", "estado"]
GRADOS = ["1", "2", "3", "4", "5"]          # secundaria
SECCIONES = ["A", "B", "C", "D", "E"]
CUPO_POR_SECCION = 30                        # vacantes por aula
ACTIVA = "ACTIVA"
ANULADA = "ANULADA"

# Colores ANSI para la consola (se desactivan con la variable NO_COLOR)
os.system("")  # activa los colores en la terminal de Windows
if os.environ.get("NO_COLOR"):
    VERDE = ROJO = AMARILLO = AZUL = NEGRITA = RESET = ""
else:
    VERDE, ROJO, AMARILLO, AZUL = "\033[92m", "\033[91m", "\033[93m", "\033[96m"
    NEGRITA, RESET = "\033[1m", "\033[0m"


# ------------------------------------------------------------------
# 1. PERSISTENCIA
# ------------------------------------------------------------------
def cargar_matriculas(ruta=None):
    """Lee el archivo y devuelve una lista de diccionarios.
    Acepta también el formato antiguo de 7 campos (sin 'estado')."""
    ruta = ruta or RUTA
    matriculas = []
    if not os.path.exists(ruta):
        return matriculas
    with open(ruta, "r", encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()
            if not linea:
                continue
            partes = linea.split("|")
            if len(partes) == len(CAMPOS) - 1:      # archivo de la versión 1.0
                partes.append(ACTIVA)
            if len(partes) == len(CAMPOS):
                matriculas.append(dict(zip(CAMPOS, partes)))
    return matriculas


def crear_respaldo(ruta=None):
    """Copia el archivo actual a <ruta>.bak antes de sobrescribirlo."""
    ruta = ruta or RUTA
    if not os.path.exists(ruta):
        return False
    with open(ruta, "r", encoding="utf-8") as origen:
        contenido = origen.read()
    with open(ruta + ".bak", "w", encoding="utf-8") as copia:
        copia.write(contenido)
    return True


def guardar_matriculas(lista, ruta=None):
    """Hace un respaldo y luego reescribe el archivo con toda la lista."""
    ruta = ruta or RUTA
    crear_respaldo(ruta)
    with open(ruta, "w", encoding="utf-8") as f:
        for m in lista:
            f.write("|".join(m.get(c, ACTIVA if c == "estado" else "") for c in CAMPOS) + "\n")


# ------------------------------------------------------------------
# 2. VALIDACIÓN Y CÓDIGO
# ------------------------------------------------------------------
def formatear_nombre(texto):
    """'  ana   TORRES  ' -> 'Ana Torres' (quita espacios extra y capitaliza)."""
    palabras = texto.split()
    return " ".join(p.capitalize() for p in palabras)


def contar_en_aula(lista, grado, seccion):
    """Cuántas matrículas activas hay en un grado y sección."""
    total = 0
    for m in lista:
        if m["grado"] == grado and m["seccion"] == seccion and m.get("estado", ACTIVA) == ACTIVA:
            total += 1
    return total


def validar_datos(datos, lista=None, excluir_codigo=None):
    """Devuelve (True, "") si todo está OK, o (False, "mensaje de error").
    excluir_codigo: se usa al modificar, para no compararse consigo misma."""
    patron_nombre = r"[A-Za-zÁÉÍÓÚáéíóúÜüÑñ ]+"
    if not datos.get("nombres", "").strip():
        return False, "El nombre no puede estar vacío"
    if not re.fullmatch(patron_nombre, datos["nombres"].strip()):
        return False, "El nombre solo puede tener letras y espacios"
    if not re.fullmatch(r"\d{8}", datos.get("dni", "")):
        return False, "El DNI debe tener exactamente 8 dígitos"
    if datos.get("grado", "") not in GRADOS:
        return False, "El grado debe ser 1, 2, 3, 4 o 5"
    if datos.get("seccion", "").upper() not in SECCIONES:
        return False, "La sección debe ser A, B, C, D o E"
    if not datos.get("apoderado", "").strip():
        return False, "Debe indicar el nombre del apoderado"
    if not re.fullmatch(patron_nombre, datos["apoderado"].strip()):
        return False, "El apoderado solo puede tener letras y espacios"
    if lista is not None:
        for m in lista:
            if m["codigo"] == excluir_codigo or m.get("estado", ACTIVA) != ACTIVA:
                continue
            if m["dni"] == datos["dni"]:
                return False, f"Ya existe una matrícula activa con ese DNI ({m['codigo']})"
        ocupados = 0
        for m in lista:
            if m["codigo"] != excluir_codigo and m.get("estado", ACTIVA) == ACTIVA \
                    and m["grado"] == datos["grado"] and m["seccion"] == datos["seccion"].upper():
                ocupados += 1
        if ocupados >= CUPO_POR_SECCION:
            return False, f"No hay vacantes en {datos['grado']}° {datos['seccion'].upper()} (cupo {CUPO_POR_SECCION})"
    return True, ""


def generar_codigo(lista):
    """Correlativo tipo MAT-0001, MAT-0002, ...
    Cuenta también las anuladas, así un código nunca se reutiliza."""
    numeros = []
    for m in lista:
        n = m["codigo"].split("-")[-1]
        if n.isdigit():
            numeros.append(int(n))
    numero = max(numeros) + 1 if numeros else 1
    return f"MAT-{numero:04d}"


# ------------------------------------------------------------------
# 3. REGISTRO, MODIFICACIÓN Y ANULACIÓN
# ------------------------------------------------------------------
def pedir_datos():
    return {
        "nombres": input("  Nombres y apellidos : ").strip(),
        "dni": input("  DNI (8 dígitos)     : ").strip(),
        "grado": input("  Grado (1-5)         : ").strip(),
        "seccion": input("  Sección (A-E)       : ").strip().upper(),
        "apoderado": input("  Apoderado           : ").strip(),
    }


def registrar_matricula(lista, datos=None, ruta=None):
    """Junta pedir_datos + validar + generar código + guardar. Devuelve (ok, mensaje)."""
    if datos is None:
        datos = pedir_datos()
    datos = dict(datos)                               # copia: no altera el original
    datos["seccion"] = datos.get("seccion", "").strip().upper()
    datos["grado"] = datos.get("grado", "").strip()
    ok, error = validar_datos(datos, lista)
    if not ok:
        return False, error
    datos["nombres"] = formatear_nombre(datos["nombres"])
    datos["apoderado"] = formatear_nombre(datos["apoderado"])
    datos["codigo"] = generar_codigo(lista)
    datos["fecha"] = datetime.now().strftime("%Y-%m-%d")
    datos["estado"] = ACTIVA
    lista.append(datos)
    guardar_matriculas(lista, ruta)
    return True, f"Matrícula registrada con código {datos['codigo']}"


def modificar_matricula(lista, codigo, cambios, ruta=None):
    """Cambia grado, sección y/o apoderado de una matrícula activa."""
    m = buscar_por_codigo(lista, codigo)
    if m is None:
        return False, "No existe una matrícula con ese código"
    if m["estado"] != ACTIVA:
        return False, "No se puede modificar una matrícula anulada"
    nuevo = dict(m)
    for campo in ["grado", "seccion", "apoderado"]:
        valor = cambios.get(campo, "").strip()
        if valor:
            nuevo[campo] = valor.upper() if campo == "seccion" else valor
    ok, error = validar_datos(nuevo, lista, excluir_codigo=m["codigo"])
    if not ok:
        return False, error
    nuevo["apoderado"] = formatear_nombre(nuevo["apoderado"])
    m.update(nuevo)
    guardar_matriculas(lista, ruta)
    return True, f"Matrícula {m['codigo']} actualizada"


def anular_matricula(lista, codigo, ruta=None):
    """No borra el registro: lo marca como ANULADA (trazabilidad)."""
    m = buscar_por_codigo(lista, codigo)
    if m is None:
        return False, "No existe una matrícula con ese código"
    if m["estado"] == ANULADA:
        return False, "La matrícula ya estaba anulada"
    m["estado"] = ANULADA
    guardar_matriculas(lista, ruta)
    return True, f"Matrícula {m['codigo']} anulada (el código no se reutilizará)"


# ------------------------------------------------------------------
# 4. BÚSQUEDA
# ------------------------------------------------------------------
def buscar_por_codigo(lista, codigo):
    """Búsqueda lineal por código. Devuelve el registro o None."""
    for m in lista:
        if m["codigo"].upper() == codigo.strip().upper():
            return m
    return None


def buscar_por_dni(lista, dni):
    """Búsqueda lineal por DNI. Prioriza la matrícula activa."""
    encontrado = None
    for m in lista:
        if m["dni"] == dni.strip():
            if m.get("estado", ACTIVA) == ACTIVA:
                return m
            encontrado = m
    return encontrado


def filtrar_activas(lista):
    return [m for m in lista if m.get("estado", ACTIVA) == ACTIVA]


# ------------------------------------------------------------------
# 5. ORDENAMIENTO (inserción, sin usar sorted)
# ------------------------------------------------------------------
def clave(m, campo):
    """Valor por el que se compara. 'aula' = grado + sección + nombre."""
    if campo == "aula":
        return (m["grado"] + m["seccion"] + m["nombres"]).lower()
    return m[campo].lower()


def ordenar_por(lista, campo="codigo"):
    """Ordenamiento por inserción. Devuelve una copia ordenada."""
    copia = lista[:]
    for i in range(1, len(copia)):
        actual = copia[i]
        j = i - 1
        while j >= 0 and clave(copia[j], campo) > clave(actual, campo):
            copia[j + 1] = copia[j]
            j -= 1
        copia[j + 1] = actual
    return copia


# ------------------------------------------------------------------
# 6. REPORTES Y CONSTANCIA
# ------------------------------------------------------------------
def reporte_vacantes(lista):
    """Devuelve una lista de filas (grado, sección, matriculados, vacantes)
    solo de las aulas que tienen al menos un alumno."""
    filas = []
    for g in GRADOS:
        for s in SECCIONES:
            n = contar_en_aula(lista, g, s)
            if n > 0:
                filas.append((g, s, n, CUPO_POR_SECCION - n))
    return filas


def barra(n, total, ancho=20):
    llenos = round(n * ancho / total) if total else 0
    return "█" * llenos + "░" * (ancho - llenos)


def generar_constancia(m, carpeta=None):
    """Crea constancias/MAT-XXXX.txt con los datos de la matrícula."""
    carpeta = carpeta or CARPETA_CONSTANCIAS
    if not os.path.exists(carpeta):
        os.makedirs(carpeta)
    ruta = os.path.join(carpeta, m["codigo"] + ".txt")
    linea = "=" * 52
    texto = [
        linea,
        "        I.E. JOSÉ OLAYA - LA ESPERANZA, TRUJILLO",
        "             CONSTANCIA DE MATRÍCULA",
        linea,
        f"  Código     : {m['codigo']}",
        f"  Estudiante : {m['nombres']}",
        f"  DNI        : {m['dni']}",
        f"  Aula       : {m['grado']}° de secundaria - Sección {m['seccion']}",
        f"  Apoderado  : {m['apoderado']}",
        f"  Fecha      : {m['fecha']}",
        f"  Estado     : {m['estado']}",
        linea,
        "",
        "  ______________________        ______________________",
        "     Firma del apoderado            Sello de dirección",
        "",
    ]
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("\n".join(texto))
    return ruta


# ------------------------------------------------------------------
# 7. INTERFAZ DE CONSOLA
# ------------------------------------------------------------------
def ok_msg(texto):
    print(f"  {VERDE}✔ {texto}{RESET}")


def error_msg(texto):
    print(f"  {ROJO}✘ {texto}{RESET}")


def encabezado_tabla():
    print(f"  {NEGRITA}{'CÓDIGO':<9} {'ESTUDIANTE':<28} {'DNI':<9} {'AULA':<5} {'APODERADO':<24} {'FECHA':<10}{RESET}")
    print("  " + "─" * 90)


def mostrar(m):
    """Imprime una matrícula en una línea."""
    aula = f"{m['grado']}°{m['seccion']}"
    marca = f" {ROJO}[ANULADA]{RESET}" if m.get("estado") == ANULADA else ""
    print(f"  {AZUL}{m['codigo']:<9}{RESET} {m['nombres'][:28]:<28} {m['dni']:<9} "
          f"{aula:<5} {m['apoderado'][:24]:<24} {m['fecha']:<10}{marca}")


def listar_ordenado(lista, campo):
    activas = filtrar_activas(lista)
    if not activas:
        print("  No hay matrículas activas registradas.")
        return
    encabezado_tabla()
    for m in ordenar_por(activas, campo):
        mostrar(m)
    print(f"\n  Total: {len(activas)} matrícula(s) activa(s)")


def mostrar_reporte(lista):
    filas = reporte_vacantes(lista)
    if not filas:
        print("  Aún no hay alumnos matriculados.")
        return
    print(f"  {NEGRITA}AULA   OCUPACIÓN                MATRIC.  VACANTES{RESET}")
    for g, s, n, libres in filas:
        color = ROJO if libres == 0 else (AMARILLO if libres <= 5 else VERDE)
        print(f"  {g}°{s}    {color}{barra(n, CUPO_POR_SECCION)}{RESET}  {n:>5}    {libres:>5}")
    print(f"\n  Total de alumnos activos: {len(filtrar_activas(lista))}")


def titulo(texto):
    print(f"\n{AZUL}{NEGRITA}  ── {texto} ──{RESET}")


def menu():
    matriculas = cargar_matriculas()
    opcion = ""
    while opcion != "0":
        print(f"\n{AZUL}╔══════════════════════════════════════════╗")
        print(f"║ {NEGRITA}SISTEMA DE MATRÍCULAS · I.E. JOSÉ OLAYA{RESET}{AZUL}  ║")
        print(f"╚══════════════════════════════════════════╝{RESET}")
        print(f"  Alumnos activos: {len(filtrar_activas(matriculas))}")
        print("   1. Registrar matrícula")
        print("   2. Buscar por código")
        print("   3. Buscar por DNI")
        print("   4. Listar ordenado por código")
        print("   5. Listar ordenado por nombre")
        print("   6. Listar por aula (grado y sección)")
        print("   7. Modificar matrícula")
        print("   8. Anular matrícula")
        print("   9. Reporte de vacantes por aula")
        print("  10. Generar constancia de matrícula")
        print("   0. Salir")
        opcion = input("\n  Opción: ").strip()

        if opcion == "1":
            titulo("NUEVA MATRÍCULA")
            ok, msg = registrar_matricula(matriculas)
            ok_msg(msg) if ok else error_msg(msg)
        elif opcion in ("2", "3"):
            titulo("BÚSQUEDA")
            if opcion == "2":
                r = buscar_por_codigo(matriculas, input("  Código (ej. MAT-0001): "))
            else:
                r = buscar_por_dni(matriculas, input("  DNI: "))
            if r:
                encabezado_tabla()
                mostrar(r)
            else:
                error_msg("No encontrado.")
        elif opcion == "4":
            titulo("LISTADO POR CÓDIGO")
            listar_ordenado(matriculas, "codigo")
        elif opcion == "5":
            titulo("LISTADO POR NOMBRE")
            listar_ordenado(matriculas, "nombres")
        elif opcion == "6":
            titulo("LISTADO POR AULA")
            listar_ordenado(matriculas, "aula")
        elif opcion == "7":
            titulo("MODIFICAR MATRÍCULA")
            codigo = input("  Código: ")
            print("  (Deje en blanco lo que no desea cambiar)")
            cambios = {
                "grado": input("  Nuevo grado    : "),
                "seccion": input("  Nueva sección  : "),
                "apoderado": input("  Nuevo apoderado: "),
            }
            ok, msg = modificar_matricula(matriculas, codigo, cambios)
            ok_msg(msg) if ok else error_msg(msg)
        elif opcion == "8":
            titulo("ANULAR MATRÍCULA")
            codigo = input("  Código: ")
            if input(f"  ¿Seguro que desea anular {codigo.upper()}? (s/n): ").strip().lower() == "s":
                ok, msg = anular_matricula(matriculas, codigo)
                ok_msg(msg) if ok else error_msg(msg)
            else:
                print("  Operación cancelada.")
        elif opcion == "9":
            titulo(f"VACANTES POR AULA (cupo {CUPO_POR_SECCION})")
            mostrar_reporte(matriculas)
        elif opcion == "10":
            titulo("CONSTANCIA DE MATRÍCULA")
            r = buscar_por_codigo(matriculas, input("  Código: "))
            if r:
                ok_msg(f"Constancia generada en {generar_constancia(r)}")
            else:
                error_msg("No encontrado.")
        elif opcion == "0":
            print("  Hasta luego.")
        else:
            error_msg("Opción inválida.")


if __name__ == "__main__":
    menu()
