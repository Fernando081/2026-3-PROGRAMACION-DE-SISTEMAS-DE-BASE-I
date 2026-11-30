"""
Token.py
Representa un token y ofrece métodos auxiliares para validarlo y clasificarlo.
"""
from dataclasses import dataclass
from typing import Any

from TokenTypes import TokenType

# Grupos de tipos (se definen una sola vez y los reutilizan los validadores)
ARITHMETIC_OPERATORS = frozenset({
    TokenType.SUMA, TokenType.RESTA, TokenType.MULTIPLICACION,
    TokenType.DIVISION, TokenType.MODULO,
})
COMPARISON_OPERATORS = frozenset({
    TokenType.IGUAL, TokenType.DIFERENTE, TokenType.MENOR,
    TokenType.MAYOR, TokenType.MENOR_IGUAL, TokenType.MAYOR_IGUAL,
})
LOGICAL_OPERATORS = frozenset({TokenType.Y, TokenType.O, TokenType.NOT})
DELIMITERS = frozenset({
    TokenType.DOS_PUNTOS, TokenType.COMA, TokenType.PUNTO, TokenType.PUNTO_COMA,
})
OPENING_GROUPING = frozenset({
    TokenType.PAREN_IZQ, TokenType.LLAVE_IZQ, TokenType.CORCHETE_IZQ,
})
CLOSING_GROUPING = frozenset({
    TokenType.PAREN_DER, TokenType.LLAVE_DER, TokenType.CORCHETE_DER,
})
GROUPING = OPENING_GROUPING | CLOSING_GROUPING
BLOCK_END_KEYWORDS = frozenset({
    TokenType.FIN_SI, TokenType.FIN_MIENTRAS, TokenType.FIN_PARA, TokenType.FIN_REPETIR,
})

# Pares de agrupación: apertura -> cierre
GROUPING_PAIRS = {
    TokenType.PAREN_IZQ: TokenType.PAREN_DER,
    TokenType.LLAVE_IZQ: TokenType.LLAVE_DER,
    TokenType.CORCHETE_IZQ: TokenType.CORCHETE_DER,
}


@dataclass
class Token:
    type: TokenType
    lexeme: str
    literal: Any = None
    line: int = 1
    column: int = 1

    def __str__(self) -> str:
        lexema = self.lexeme.replace("\n", "\\n")
        literal = f" -> {self.literal!r}" if self.literal is not None else ""
        return f"[{self.line:>3}:{self.column:<3}] {self.type.name:<15} '{lexema}'{literal}"

    # ------------------------------------------------------------------
    # Métodos base
    # ------------------------------------------------------------------
    def is_type(self, token_type: TokenType) -> bool:
        return self.type == token_type

    def is_any(self, *token_types: TokenType) -> bool:
        return self.type in token_types

    def matches(self, token_type: TokenType, lexeme: str) -> bool:
        return self.type == token_type and self.lexeme == lexeme

    # ------------------------------------------------------------------
    # Operadores aritméticos: + - * / %
    # ------------------------------------------------------------------
    def is_arithmetic_operator(self) -> bool:
        return self.type in ARITHMETIC_OPERATORS

    def is_plus(self) -> bool:
        return self.matches(TokenType.SUMA, "+")

    def is_minus(self) -> bool:
        return self.matches(TokenType.RESTA, "-")

    def is_multiply(self) -> bool:
        return self.matches(TokenType.MULTIPLICACION, "*")

    def is_divide(self) -> bool:
        return self.matches(TokenType.DIVISION, "/")

    def is_modulo(self) -> bool:
        return self.matches(TokenType.MODULO, "%")

    # ------------------------------------------------------------------
    # Operadores de comparación: == != < > <= >=
    # ------------------------------------------------------------------
    def is_comparison_operator(self) -> bool:
        return self.type in COMPARISON_OPERATORS

    def is_equal(self) -> bool:
        return self.matches(TokenType.IGUAL, "==")

    def is_not_equal(self) -> bool:
        return self.matches(TokenType.DIFERENTE, "!=")

    def is_less(self) -> bool:
        return self.matches(TokenType.MENOR, "<")

    def is_greater(self) -> bool:
        return self.matches(TokenType.MAYOR, ">")

    def is_less_equal(self) -> bool:
        return self.matches(TokenType.MENOR_IGUAL, "<=")

    def is_greater_equal(self) -> bool:
        return self.matches(TokenType.MAYOR_IGUAL, ">=")

    # ------------------------------------------------------------------
    # Operadores lógicos: y o !
    # ------------------------------------------------------------------
    def is_logical_operator(self) -> bool:
        return self.type in LOGICAL_OPERATORS

    def is_and(self) -> bool:
        return self.matches(TokenType.Y, "y")

    def is_or(self) -> bool:
        return self.matches(TokenType.O, "o")

    def is_not(self) -> bool:
        return self.matches(TokenType.NOT, "!")

    def is_operator(self) -> bool:
        """Cualquier operador aritmético, de comparación o lógico."""
        return (self.is_arithmetic_operator()
                or self.is_comparison_operator()
                or self.is_logical_operator())

    def is_assignment(self) -> bool:
        return self.matches(TokenType.ASIGNACION, "=")

    # ------------------------------------------------------------------
    # Delimitadores: , . ; :
    # ------------------------------------------------------------------
    def is_delimiter(self) -> bool:
        return self.type in DELIMITERS

    def is_comma(self) -> bool:
        return self.matches(TokenType.COMA, ",")

    def is_dot(self) -> bool:
        return self.matches(TokenType.PUNTO, ".")

    def is_semicolon(self) -> bool:
        return self.matches(TokenType.PUNTO_COMA, ";")

    def is_colon(self) -> bool:
        return self.matches(TokenType.DOS_PUNTOS, ":")

    # ------------------------------------------------------------------
    # Agrupación: ( ) { } [ ]
    # ------------------------------------------------------------------
    def is_grouping(self) -> bool:
        return self.type in GROUPING

    def is_opening_grouping(self) -> bool:
        return self.type in OPENING_GROUPING

    def is_closing_grouping(self) -> bool:
        return self.type in CLOSING_GROUPING

    def is_left_paren(self) -> bool:
        return self.matches(TokenType.PAREN_IZQ, "(")

    def is_right_paren(self) -> bool:
        return self.matches(TokenType.PAREN_DER, ")")

    def is_left_brace(self) -> bool:
        return self.matches(TokenType.LLAVE_IZQ, "{")

    def is_right_brace(self) -> bool:
        return self.matches(TokenType.LLAVE_DER, "}")

    def is_left_bracket(self) -> bool:
        return self.matches(TokenType.CORCHETE_IZQ, "[")

    def is_right_bracket(self) -> bool:
        return self.matches(TokenType.CORCHETE_DER, "]")

    def closes(self, opening: "Token") -> bool:
        """True si este token cierra el símbolo de apertura recibido."""
        return GROUPING_PAIRS.get(opening.type) == self.type

    # ------------------------------------------------------------------
    # Literales y otros
    # ------------------------------------------------------------------
    def is_color(self) -> bool:
        return self.is_type(TokenType.COLOR)

    def is_direction(self) -> bool:
        return self.is_type(TokenType.DIRECCION)

    def is_identifier(self) -> bool:
        return self.is_type(TokenType.ID)

    def is_number(self) -> bool:
        return self.is_type(TokenType.NUMERO)

    def is_string(self) -> bool:
        return self.is_type(TokenType.CADENA)

    def is_eof(self) -> bool:
        return self.is_type(TokenType.EOF)

    def is_newline(self) -> bool:
        return self.is_type(TokenType.NUEVA_LINEA)

    def is_comment(self) -> bool:
        return self.is_type(TokenType.COMENTARIO)

    def is_error(self) -> bool:
        return self.is_type(TokenType.ERROR)

    # ------------------------------------------------------------------
    # Estructuras de control (apertura)
    # ------------------------------------------------------------------
    def is_if(self) -> bool:
        return self.matches(TokenType.SI, "si")

    def is_else(self) -> bool:
        return self.matches(TokenType.SINO, "sino")

    def is_while(self) -> bool:
        return self.matches(TokenType.MIENTRAS, "mientras")

    def is_for(self) -> bool:
        return self.matches(TokenType.PARA, "para")

    def is_repeat(self) -> bool:
        return self.matches(TokenType.REPETIR, "repetir")

    # ------------------------------------------------------------------
    # Palabras clave de cierre
    # ------------------------------------------------------------------
    def is_endif(self) -> bool:
        return self.matches(TokenType.FIN_SI, "fin_si")

    def is_endwhile(self) -> bool:
        return self.matches(TokenType.FIN_MIENTRAS, "fin_mientras")

    def is_endfor(self) -> bool:
        return self.matches(TokenType.FIN_PARA, "fin_para")

    def is_endrepeat(self) -> bool:
        return self.matches(TokenType.FIN_REPETIR, "fin_repetir")

    def is_block_end(self) -> bool:
        """Cualquier palabra clave de cierre de estructura de control."""
        return self.type in BLOCK_END_KEYWORDS
