"""
main.py
Punto de entrada: integra Scanner + ErrorHandler + ErrorReporter.

Uso:
    python main.py                 -> analiza el programa de ejemplo (con errores)
    python main.py --correcto      -> analiza un programa sin errores
    python main.py archivo.txt     -> analiza un archivo
"""
import sys

from error_handler import ErrorHandler
from error_reporter import ErrorReporter
from Scanner import Scanner

# Programa de ejemplo con errores léxicos intencionales.
# Las líneas 4, 5, 6 y 8 están indentadas con TABULADORES para comprobar
# que el puntero ^ conserva la alineación.
CODIGO_CON_ERRORES = (
    "inicio\n"
    "    contador = 007;\n"
    "    precio = 3.14.15 @ 2;\n"
    "\tsi (contador >= 10) entonces\n"
    "\t\tvalor = 12abc # 3;\n"
    "\tfin_si\n"
    "    nombre_de_variable_excesivamente_largo_para_el_lenguaje = 1;\n"
    "\t\tescribir(\"Hola mundo);\n"
    "fin\n"
)

CODIGO_CORRECTO = """\
inicio
    contador = 0;
    mientras (contador < 5) hacer
        contador = contador + 1;
    fin_mientras
    si (contador == 5 y !falso) entonces
        escribir("listo");
    fin_si
fin
"""


def analizar(code: str, nombre_archivo: str = "<entrada>") -> bool:
    """Ejecuta el análisis léxico completo. Devuelve True si no hubo errores."""
    print("--- INICIANDO ANÁLISIS LÉXICO ---")
    print(f"Archivo: {nombre_archivo}\n")
    for i, linea in enumerate(code.split("\n")[:-1] if code.endswith("\n") else code.split("\n"), 1):
        print(f"{i:>3} | {linea}")

    # 1. Instanciar el manejador de errores
    error_handler = ErrorHandler()

    # 2. Instanciar el Scanner pasando el error_handler
    scanner = Scanner(code, error_handler)

    # 3. Escanear tokens
    tokens = scanner.scan_tokens()

    # 4. Mostrar tokens reconocidos
    print("\n=== TOKENS GENERADOS ===")
    for token in tokens:
        if not token.is_newline():
            print(token)

    # 5. Imprimir errores y advertencias formateados con contexto de código
    ErrorReporter.print_errors(
        error_handler.errores,
        error_handler.warnings,
        source_code=code,
        nombre_archivo=nombre_archivo,
    )

    # 6. Resumen de estado
    print(f"Resumen: {len(tokens)} tokens, {error_handler.resumen()}")
    if error_handler.has_errores:
        print("\n⚠ El análisis léxico encontró errores. La ejecución posterior se ha detenido.")
        return False

    print("\n✅ Análisis léxico completado sin errores.")
    if error_handler.has_warnings:
        print("   (hay advertencias, pero no impiden continuar)")
    print("   -> Se puede continuar con el análisis sintáctico.")
    return True


def main() -> int:
    args = sys.argv[1:]
    if args and args[0] == "--correcto":
        ok = analizar(CODIGO_CORRECTO, "correcto.psc")
    elif args:
        try:
            with open(args[0], encoding="utf-8") as f:
                ok = analizar(f.read(), args[0])
        except OSError as e:
            print(f"No se pudo abrir el archivo: {e}")
            return 2
    else:
        ok = analizar(CODIGO_CON_ERRORES, "ejemplo.psc")

    # Validación del estado final: código de salida distinto de 0 si hubo errores
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
