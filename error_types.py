"""
error_types.py
Catálogo de tipos de error del compilador: niveles, fases, estructuras y códigos.
"""
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Optional


class NivelError(Enum):
    """Gravedad del problema detectado."""
    ADVERTENCIA = "advertencia"   # No detiene la compilación
    ERROR = "error"               # Se sigue analizando, pero no se generará salida
    FATAL = "fatal"               # Detiene el análisis de inmediato


class FaseError(Enum):
    """Fase del compilador en la que se detecta el problema."""
    LEXICA = "léxica"
    SINTACTICA = "sintáctica"
    SEMANTICA = "semántica"


@dataclass(frozen=True)
class ErrorCode:
    """Definición estática de un tipo de error (vive en el catálogo)."""
    codigo: str                    # Identificador único, p. ej. "L001"
    plantilla: str                 # Mensaje con campos {nombre} a rellenar
    nivel: NivelError
    fase: FaseError
    sugerencia: str = ""           # Ayuda para corregir el problema

    def formatear(self, **datos) -> str:
        try:
            return self.plantilla.format(**datos)
        except (KeyError, IndexError):
            return self.plantilla


@dataclass
class CompilerError:
    """Ocurrencia concreta de un error en una posición del código fuente."""
    code: ErrorCode
    mensaje: str
    linea: int
    columna: int
    posicion: int = 0              # Índice absoluto dentro de la fuente
    longitud: int = 1              # Cantidad de caracteres a subrayar
    lexema: str = ""
    sugerencia: Optional[str] = None
    datos: Dict = field(default_factory=dict)

    @property
    def codigo(self) -> str:
        return self.code.codigo

    @property
    def nivel(self) -> NivelError:
        return self.code.nivel

    @property
    def fase(self) -> FaseError:
        return self.code.fase

    @property
    def es_advertencia(self) -> bool:
        return self.nivel == NivelError.ADVERTENCIA

    @property
    def es_fatal(self) -> bool:
        return self.nivel == NivelError.FATAL

    def __str__(self) -> str:
        return (f"{self.nivel.value}[{self.codigo}] ({self.fase.value}) "
                f"línea {self.linea}, columna {self.columna}: {self.mensaje}")


# ----------------------------------------------------------------------
# Diccionarios de códigos de error
# ----------------------------------------------------------------------
L, S, M = FaseError.LEXICA, FaseError.SINTACTICA, FaseError.SEMANTICA
ERR, ADV, FAT = NivelError.ERROR, NivelError.ADVERTENCIA, NivelError.FATAL

ERRORES_LEXICOS: Dict[str, ErrorCode] = {
    "L001": ErrorCode("L001", "Carácter desconocido '{caracter}'", ERR, L,
                      "Elimina el carácter o revisa que pertenezca al lenguaje."),
    "L002": ErrorCode("L002", "Cadena sin terminar", ERR, L,
                      "Agrega la comilla doble (\") de cierre."),
    "L003": ErrorCode("L003", "Número mal formado '{lexema}'", ERR, L,
                      "Un número solo puede contener dígitos y un punto decimal."),
    "L004": ErrorCode("L004", "Comentario de bloque sin cerrar", ERR, L,
                      "Cierra el comentario con */."),
    "L005": ErrorCode("L005", "Identificador demasiado largo ({caracteres} caracteres, máximo {maximo})",
                      ADV, L, "Usa un nombre más corto."),
    "L006": ErrorCode("L006", "Número con ceros a la izquierda '{lexema}'", ADV, L,
                      "Quita los ceros iniciales."),
    "L099": ErrorCode("L099", "Demasiados errores ({cantidad}); se detiene el análisis", FAT, L,
                      "Corrige los errores anteriores y vuelve a compilar."),
}

ERRORES_SINTACTICOS: Dict[str, ErrorCode] = {
    "S001": ErrorCode("S001", "Token inesperado '{lexema}'", ERR, S),
    "S002": ErrorCode("S002", "Se esperaba '{esperado}' pero se encontró '{lexema}'", ERR, S),
    "S003": ErrorCode("S003", "Falta '{cierre}' para cerrar la estructura '{apertura}'", ERR, S,
                      "Cada si/mientras/para/repetir debe cerrarse con su fin_*."),
    "S004": ErrorCode("S004", "Paréntesis, llave o corchete sin cerrar '{lexema}'", ERR, S),
    "S005": ErrorCode("S005", "Fin de archivo inesperado", FAT, S),
}

ERRORES_SEMANTICOS: Dict[str, ErrorCode] = {
    "M001": ErrorCode("M001", "Variable '{nombre}' no declarada", ERR, M,
                      "Declara o asigna la variable antes de usarla."),
    "M002": ErrorCode("M002", "Tipos incompatibles: {izquierdo} y {derecho}", ERR, M),
    "M003": ErrorCode("M003", "Variable '{nombre}' redeclarada", ADV, M),
    "M004": ErrorCode("M004", "División entre cero", ERR, M),
    "M005": ErrorCode("M005", "Variable '{nombre}' declarada pero no usada", ADV, M),
}

CATALOGO: Dict[str, ErrorCode] = {**ERRORES_LEXICOS, **ERRORES_SINTACTICOS, **ERRORES_SEMANTICOS}


def obtener_codigo(codigo: str) -> ErrorCode:
    """Busca un código en el catálogo; lanza KeyError si no existe."""
    return CATALOGO[codigo]
