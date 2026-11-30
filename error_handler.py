"""
error_handler.py
Manejador central de errores: almacena errores y advertencias, controla
las banderas de estado y detiene el análisis ante errores fatales.
"""
from typing import List

from error_types import CompilerError, NivelError, obtener_codigo


class FatalError(Exception):
    """Se lanza solo desde el ErrorHandler cuando un error impide continuar."""

    def __init__(self, error: CompilerError):
        super().__init__(str(error))
        self.error = error


class ErrorHandler:
    MAX_LONGITUD_ID = 31

    def __init__(self, max_errores: int = 25):
        self.errores: List[CompilerError] = []
        self.warnings: List[CompilerError] = []
        self.max_errores = max_errores
        # Banderas de estado
        self.has_errores = False
        self.has_warnings = False
        self.has_fatal = False

    # ------------------------------------------------------------------
    # Registro general
    # ------------------------------------------------------------------
    def report(self, codigo: str, linea: int, columna: int, posicion: int = 0,
               lexema: str = "", longitud: int = 1, **datos) -> CompilerError:
        """Crea un CompilerError a partir del catálogo y lo almacena."""
        code = obtener_codigo(codigo)
        error = CompilerError(
            code=code,
            mensaje=code.formatear(lexema=lexema, **datos),
            linea=linea,
            columna=columna,
            posicion=posicion,
            longitud=max(1, longitud),
            lexema=lexema,
            sugerencia=code.sugerencia or None,
            datos=datos,
        )

        if code.nivel == NivelError.ADVERTENCIA:
            self.warnings.append(error)
            self.has_warnings = True
            return error

        self.errores.append(error)
        self.has_errores = True

        if code.nivel == NivelError.FATAL:
            self.has_fatal = True
            raise FatalError(error)

        if len(self.errores) >= self.max_errores:
            self.report("L099", linea, columna, posicion, cantidad=len(self.errores))

        return error

    # ------------------------------------------------------------------
    # Métodos utilitarios (fase léxica)
    # ------------------------------------------------------------------
    def report_unknown_char(self, caracter: str, linea: int, columna: int, posicion: int = 0):
        return self.report("L001", linea, columna, posicion, lexema=caracter, caracter=caracter)

    def report_unterminated_string(self, linea: int, columna: int, posicion: int = 0):
        return self.report("L002", linea, columna, posicion, lexema='"')

    def report_invalid_number(self, lexema: str, linea: int, columna: int, posicion: int = 0):
        return self.report("L003", linea, columna, posicion, lexema=lexema, longitud=len(lexema))

    def report_unterminated_comment(self, linea: int, columna: int, posicion: int = 0):
        return self.report("L004", linea, columna, posicion, lexema="/*", longitud=2)

    def report_long_identifier(self, lexema: str, linea: int, columna: int, posicion: int = 0):
        return self.report("L005", linea, columna, posicion, lexema=lexema, longitud=len(lexema),
                           caracteres=len(lexema), maximo=self.MAX_LONGITUD_ID)

    def report_leading_zeros(self, lexema: str, linea: int, columna: int, posicion: int = 0):
        return self.report("L006", linea, columna, posicion, lexema=lexema, longitud=len(lexema))

    # ------------------------------------------------------------------
    # Métodos utilitarios (fases posteriores)
    # ------------------------------------------------------------------
    def report_unexpected_token(self, token):
        return self.report("S001", token.line, token.column, lexema=token.lexeme,
                           longitud=len(token.lexeme))

    def report_expected(self, esperado: str, token):
        return self.report("S002", token.line, token.column, lexema=token.lexeme,
                           longitud=len(token.lexeme), esperado=esperado)

    def report_undeclared_variable(self, token):
        return self.report("M001", token.line, token.column, lexema=token.lexeme,
                           longitud=len(token.lexeme), nombre=token.lexeme)

    # ------------------------------------------------------------------
    # Consultas y control
    # ------------------------------------------------------------------
    @property
    def error_count(self) -> int:
        return len(self.errores)

    @property
    def warning_count(self) -> int:
        return len(self.warnings)

    def puede_continuar(self) -> bool:
        """True si la siguiente fase del compilador puede ejecutarse."""
        return not self.has_errores

    def todos(self) -> List[CompilerError]:
        """Errores y advertencias ordenados por posición en el código."""
        return sorted(self.errores + self.warnings, key=lambda e: (e.linea, e.columna))

    def clear(self) -> None:
        self.errores.clear()
        self.warnings.clear()
        self.has_errores = self.has_warnings = self.has_fatal = False

    def resumen(self) -> str:
        return f"{self.error_count} error(es), {self.warning_count} advertencia(s)"
