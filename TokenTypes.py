"""
TokenTypes.py
Catálogo de tipos de token del analizador léxico de pseudocódigo.
"""
from enum import Enum, auto


class TokenType(Enum):
    # ---------- Literales ----------
    NUMERO = auto()
    CADENA = auto()
    ID = auto()
    COLOR = auto()
    DIRECCION = auto()

    # ---------- Palabras clave ----------
    INICIO = auto()
    FIN = auto()
    SI = auto()
    ENTONCES = auto()
    SINO = auto()
    MIENTRAS = auto()
    HACER = auto()
    PARA = auto()
    DESDE = auto()
    HASTA = auto()
    REPETIR = auto()
    ESCRIBIR = auto()
    LEER = auto()
    VERDADERO = auto()
    FALSO = auto()

    # ---------- Palabras clave de cierre ----------
    FIN_SI = auto()
    FIN_MIENTRAS = auto()
    FIN_PARA = auto()
    FIN_REPETIR = auto()

    # ---------- Operadores aritméticos ----------
    SUMA = auto()            # +
    RESTA = auto()           # -
    MULTIPLICACION = auto()  # *
    DIVISION = auto()        # /
    MODULO = auto()          # %

    # ---------- Operadores de comparación ----------
    IGUAL = auto()           # ==
    DIFERENTE = auto()       # !=
    MENOR = auto()           # <
    MAYOR = auto()           # >
    MENOR_IGUAL = auto()     # <=
    MAYOR_IGUAL = auto()     # >=

    # ---------- Operadores lógicos ----------
    Y = auto()               # y
    O = auto()               # o
    NOT = auto()             # !

    # ---------- Asignación ----------
    ASIGNACION = auto()      # =

    # ---------- Delimitadores ----------
    COMA = auto()            # ,
    PUNTO = auto()           # .
    PUNTO_COMA = auto()      # ;
    DOS_PUNTOS = auto()      # :

    # ---------- Agrupación ----------
    PAREN_IZQ = auto()       # (
    PAREN_DER = auto()       # )
    LLAVE_IZQ = auto()       # {
    LLAVE_DER = auto()       # }
    CORCHETE_IZQ = auto()    # [
    CORCHETE_DER = auto()    # ]

    # ---------- Especiales ----------
    NUEVA_LINEA = auto()
    COMENTARIO = auto()
    ERROR = auto()
    EOF = auto()


# Diccionario de palabras reservadas: lexema -> TokenType
KEYWORDS = {
    "inicio": TokenType.INICIO,
    "fin": TokenType.FIN,
    "si": TokenType.SI,
    "entonces": TokenType.ENTONCES,
    "sino": TokenType.SINO,
    "mientras": TokenType.MIENTRAS,
    "hacer": TokenType.HACER,
    "para": TokenType.PARA,
    "desde": TokenType.DESDE,
    "hasta": TokenType.HASTA,
    "repetir": TokenType.REPETIR,
    "escribir": TokenType.ESCRIBIR,
    "leer": TokenType.LEER,
    "verdadero": TokenType.VERDADERO,
    "falso": TokenType.FALSO,
    # Palabras clave de cierre
    "fin_si": TokenType.FIN_SI,
    "fin_mientras": TokenType.FIN_MIENTRAS,
    "fin_para": TokenType.FIN_PARA,
    "fin_repetir": TokenType.FIN_REPETIR,
    # Operadores lógicos escritos como palabra
    "y": TokenType.Y,
    "o": TokenType.O,
}

# Colores y direcciones reconocidos como literales especiales
COLORS = {"rojo", "verde", "azul", "amarillo", "negro", "blanco"}
DIRECTIONS = {"arriba", "abajo", "izquierda", "derecha"}

# Símbolos de un solo carácter: carácter -> TokenType
SINGLE_CHAR_TOKENS = {
    "+": TokenType.SUMA,
    "-": TokenType.RESTA,
    "*": TokenType.MULTIPLICACION,
    "%": TokenType.MODULO,
    ",": TokenType.COMA,
    ".": TokenType.PUNTO,
    ";": TokenType.PUNTO_COMA,
    ":": TokenType.DOS_PUNTOS,
    "(": TokenType.PAREN_IZQ,
    ")": TokenType.PAREN_DER,
    "{": TokenType.LLAVE_IZQ,
    "}": TokenType.LLAVE_DER,
    "[": TokenType.CORCHETE_IZQ,
    "]": TokenType.CORCHETE_DER,
}
