"""
error_reporter.py
Da formato a los errores: muestra la línea exacta del código fuente y coloca
un puntero (^) bajo la columna donde se detectó el problema.
"""
from typing import List, Optional

from error_types import CompilerError, NivelError


class ErrorReporter:
    ICONOS = {
        NivelError.ADVERTENCIA: "⚠",
        NivelError.ERROR: "✖",
        NivelError.FATAL: "☠",
    }

    @staticmethod
    def get_source_line(source_code: str, linea: int) -> str:
        """Devuelve el texto de la línea indicada (1-based), sin el salto de línea."""
        lineas = source_code.split("\n")
        if 1 <= linea <= len(lineas):
            return lineas[linea - 1].rstrip("\r")
        return ""

    @staticmethod
    def build_pointer(linea_codigo: str, columna: int, longitud: int = 1) -> str:
        """
        Construye la línea del puntero. Los caracteres anteriores a la columna se
        sustituyen por espacios, pero los tabuladores se conservan como '\\t' para
        que el ^ quede alineado sin importar el ancho de tabulación de la terminal.
        """
        prefijo = linea_codigo[:max(0, columna - 1)]
        relleno = "".join("\t" if ch == "\t" else " " for ch in prefijo)
        disponible = max(1, len(linea_codigo) - (columna - 1))
        return relleno + "^" + "~" * (min(longitud, disponible) - 1)

    @classmethod
    def format_error(cls, error: CompilerError, source_code: str,
                     nombre_archivo: str = "<entrada>") -> str:
        linea_codigo = cls.get_source_line(source_code, error.linea)
        ancho = len(str(error.linea))
        margen = " " * ancho
        icono = cls.ICONOS.get(error.nivel, "")

        partes = [
            f"{icono} {error.nivel.value}[{error.codigo}] ({error.fase.value}): {error.mensaje}",
            f"{margen}--> {nombre_archivo}:{error.linea}:{error.columna}",
            f"{margen} |",
            f"{error.linea} | {linea_codigo}",
            f"{margen} | {cls.build_pointer(linea_codigo, error.columna, error.longitud)}",
        ]
        if error.sugerencia:
            partes.append(f"{margen} = sugerencia: {error.sugerencia}")
        return "\n".join(partes)

    @classmethod
    def print_errors(cls, errores: List[CompilerError], warnings: Optional[List[CompilerError]] = None,
                     source_code: str = "", nombre_archivo: str = "<entrada>") -> None:
        warnings = warnings or []
        if not errores and not warnings:
            print("\nNo se encontraron errores ni advertencias.")
            return

        todos = sorted(errores + warnings, key=lambda e: (e.linea, e.columna))
        print(f"\n=== ERRORES Y ADVERTENCIAS ({len(errores)} error(es), "
              f"{len(warnings)} advertencia(s)) ===\n")
        for error in todos:
            print(cls.format_error(error, source_code, nombre_archivo))
            print()
