"""
Scanner.py
Motor de escaneo: recorre el código fuente carácter por carácter y produce tokens.
"""
from typing import List

from Token import Token
from TokenTypes import (COLORS, DIRECTIONS, KEYWORDS, SINGLE_CHAR_TOKENS,
                        TokenType)


class Scanner:
    def __init__(self, source: str, keep_comments: bool = False):
        self.source = source
        self.keep_comments = keep_comments
        self.tokens: List[Token] = []
        self.errors: List[str] = []
        self.start = 0
        self.current = 0
        self.line = 1
        self.line_start = 0   # índice donde inicia la línea actual
        self.start_column = 1

    # ------------------------------------------------------------------
    # Punto de entrada
    # ------------------------------------------------------------------
    def scan_tokens(self) -> List[Token]:
        while not self.is_at_end():
            self.start = self.current
            self.start_column = self.current - self.line_start + 1
            self.scan_token()
        self.tokens.append(Token(TokenType.EOF, "", None, self.line,
                                 self.current - self.line_start + 1))
        return self.tokens

    def scan_token(self) -> None:
        c = self.advance()

        # Espacios en blanco
        if c in " \t\r":
            return
        if c == "\n":
            self.new_line()
            return

        # Operadores / delimitadores / agrupación de un solo carácter
        if c in SINGLE_CHAR_TOKENS:
            self.add_token(SINGLE_CHAR_TOKENS[c])
            return

        # Operadores de uno o dos caracteres
        if c == "=":
            self.add_token(TokenType.IGUAL_IGUAL if self.match("=") else TokenType.ASIGNACION)
        elif c == "!":
            self.add_token(TokenType.DIFERENTE if self.match("=") else TokenType.NO)
        elif c == "<":
            self.add_token(TokenType.MENOR_IGUAL if self.match("=") else TokenType.MENOR)
        elif c == ">":
            self.add_token(TokenType.MAYOR_IGUAL if self.match("=") else TokenType.MAYOR)
        elif c == "/":
            if self.match("/"):
                self.line_comment()
            else:
                self.add_token(TokenType.DIVISION)
        elif c == '"':
            self.string()
        elif c.isdigit():
            self.number()
        elif self.is_alpha(c):
            self.identifier()
        else:
            self.error(f"Carácter inesperado '{c}'")

    # ------------------------------------------------------------------
    # Lectura de la fuente
    # ------------------------------------------------------------------
    def is_at_end(self) -> bool:
        return self.current >= len(self.source)

    def advance(self) -> str:
        c = self.source[self.current]
        self.current += 1
        return c

    def peek(self) -> str:
        return "\0" if self.is_at_end() else self.source[self.current]

    def peek_next(self) -> str:
        if self.current + 1 >= len(self.source):
            return "\0"
        return self.source[self.current + 1]

    def match(self, expected: str) -> bool:
        if self.is_at_end() or self.source[self.current] != expected:
            return False
        self.current += 1
        return True

    def new_line(self) -> None:
        self.line += 1
        self.line_start = self.current

    @staticmethod
    def is_alpha(c: str) -> bool:
        return c.isalpha() or c == "_"

    def is_alphanumeric(self, c: str) -> bool:
        return self.is_alpha(c) or c.isdigit()

    # ------------------------------------------------------------------
    # Construcción de tokens
    # ------------------------------------------------------------------
    def add_token(self, token_type: TokenType, literal=None) -> None:
        lexeme = self.source[self.start:self.current]
        self.tokens.append(Token(token_type, lexeme, literal, self.line, self.start_column))

    def error(self, message: str) -> None:
        self.errors.append(f"[línea {self.line}, col {self.start_column}] {message}")
        self.add_token(TokenType.ERROR)

    def line_comment(self) -> None:
        while self.peek() != "\n" and not self.is_at_end():
            self.advance()
        if self.keep_comments:
            self.add_token(TokenType.COMENTARIO)

    def string(self) -> None:
        start_line, start_col, start_line_start = self.line, self.start_column, self.line_start
        while self.peek() != '"' and not self.is_at_end():
            if self.peek() == "\n":
                self.advance()
                self.new_line()
            else:
                self.advance()
        if self.is_at_end():
            self.line, self.start_column = start_line, start_col
            self.error("Cadena sin cerrar")
            self.line_start = start_line_start
            return
        self.advance()  # comilla de cierre
        value = self.source[self.start + 1:self.current - 1]
        self.tokens.append(Token(TokenType.CADENA, self.source[self.start:self.current],
                                 value, start_line, start_col))

    def number(self) -> None:
        while self.peek().isdigit():
            self.advance()
        # Parte decimal: solo si después del punto hay un dígito
        if self.peek() == "." and self.peek_next().isdigit():
            self.advance()
            while self.peek().isdigit():
                self.advance()
        text = self.source[self.start:self.current]
        self.add_token(TokenType.NUMERO, float(text) if "." in text else int(text))

    def identifier(self) -> None:
        while self.is_alphanumeric(self.peek()):
            self.advance()
        text = self.source[self.start:self.current]
        lowered = text.lower()
        if lowered in KEYWORDS:
            self.add_token(KEYWORDS[lowered])
        elif lowered in COLORS:
            self.add_token(TokenType.COLOR, lowered)
        elif lowered in DIRECTIONS:
            self.add_token(TokenType.DIRECCION, lowered)
        else:
            self.add_token(TokenType.ID)
