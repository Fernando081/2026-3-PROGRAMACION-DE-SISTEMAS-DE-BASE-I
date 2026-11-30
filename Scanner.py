"""
Scanner.py
Analizador léxico. Las anomalías léxicas NO lanzan excepciones de Python:
se reportan al ErrorHandler inyectado y el escaneo continúa.
"""
from typing import List, Optional

from error_handler import ErrorHandler, FatalError
from Token import Token
from TokenTypes import COLORS, DIRECTIONS, KEYWORDS, TokenType


class Scanner:
    def __init__(self, fuente: str, error_handler: Optional[ErrorHandler] = None):
        self.fuente = fuente
        self.tokens: List[Token] = []
        self.inicio = 0          # índice donde comienza el lexema actual
        self.actual = 0          # índice del siguiente carácter a leer
        self.linea = 1
        self.columna = 1         # columna del siguiente carácter a leer
        self.col_inicio = 1      # columna donde comienza el lexema actual
        self.posicion = 0

        # Inyección del manejador de errores
        self.error_handler = error_handler if error_handler is not None else ErrorHandler()

    # ------------------------------------------------------------------
    # Punto de entrada
    # ------------------------------------------------------------------
    def scan_tokens(self) -> List[Token]:
        try:
            while not self.is_at_end():
                self.inicio = self.actual
                self.col_inicio = self.columna
                self.scan_token()
        except FatalError:
            # El ErrorHandler ya registró el error fatal: solo se detiene el escaneo.
            pass
        self.tokens.append(Token(TokenType.EOF, "", None, self.linea, self.columna))
        return self.tokens

    def scan_token(self):
        c = self.advance()

        if c == '(': self.add_token(TokenType.PAREN_IZQ)
        elif c == ')': self.add_token(TokenType.PAREN_DER)
        elif c == '{': self.add_token(TokenType.LLAVE_IZQ)
        elif c == '}': self.add_token(TokenType.LLAVE_DER)
        elif c == '[': self.add_token(TokenType.CORCHETE_IZQ)
        elif c == ']': self.add_token(TokenType.CORCHETE_DER)
        elif c == ',': self.add_token(TokenType.COMA)
        elif c == '.': self.add_token(TokenType.PUNTO)
        elif c == ';': self.add_token(TokenType.PUNTO_COMA)
        elif c == ':': self.add_token(TokenType.DOS_PUNTOS)
        elif c == '=':
            self.add_token(TokenType.IGUAL if self.match('=') else TokenType.ASIGNACION)
        elif c == '!':
            self.add_token(TokenType.DIFERENTE if self.match('=') else TokenType.NOT)
        elif c == '<':
            self.add_token(TokenType.MENOR_IGUAL if self.match('=') else TokenType.MENOR)
        elif c == '>':
            self.add_token(TokenType.MAYOR_IGUAL if self.match('=') else TokenType.MAYOR)
        elif c == '+': self.add_token(TokenType.SUMA)
        elif c == '-': self.add_token(TokenType.RESTA)
        elif c == '*': self.add_token(TokenType.MULTIPLICACION)
        elif c == '/':
            if self.match('/'):
                while self.peek() != '\n' and not self.is_at_end():
                    self.advance()
            elif self.match('*'):
                self.block_comment()
            else:
                self.add_token(TokenType.DIVISION)
        elif c == '%': self.add_token(TokenType.MODULO)
        elif c in ' \t\r':
            pass
        elif c == '\n':
            self.add_token(TokenType.NUEVA_LINEA)
            self.new_line()
        elif c == '"':
            self.string()
        elif c.isdigit():
            self.number()
        elif c.isalpha() or c == '_':
            self.identifier()
        else:
            # En lugar de lanzar una excepción, se reporta al error_handler
            col_error = max(1, self.columna - 1)
            self.error_handler.report_unknown_char(c, self.linea, col_error, self.inicio)

    # ------------------------------------------------------------------
    # Lexemas compuestos
    # ------------------------------------------------------------------
    def string(self):
        # 1. Capturar la posición exacta de la comilla de apertura (")
        linea_inicio = self.linea
        col_inicio = max(1, self.columna - 1)
        pos_inicio = self.inicio

        while self.peek() != '"' and not self.is_at_end():
            if self.advance() == '\n':
                self.new_line()

        if self.is_at_end():
            # Pasamos la línea y columna donde se abrió la cadena
            self.error_handler.report_unterminated_string(
                linea=linea_inicio,
                columna=col_inicio,
                posicion=pos_inicio
            )
            return
        self.advance()  # comilla de cierre
        value = self.fuente[self.inicio + 1:self.actual - 1]
        self.tokens.append(Token(TokenType.CADENA, self.fuente[self.inicio:self.actual],
                                 value, linea_inicio, col_inicio))

    def block_comment(self):
        linea_inicio, col_inicio, pos_inicio = self.linea, self.col_inicio, self.inicio
        while not (self.peek() == '*' and self.peek_next() == '/'):
            if self.is_at_end():
                self.error_handler.report_unterminated_comment(linea_inicio, col_inicio, pos_inicio)
                return
            if self.advance() == '\n':
                self.new_line()
        self.advance()  # *
        self.advance()  # /

    def number(self):
        while self.peek().isdigit():
            self.advance()
        if self.peek() == '.' and self.peek_next().isdigit():
            self.advance()
            while self.peek().isdigit():
                self.advance()

        # Número seguido de letras o de otro punto decimal: 12abc, 3.14.15
        if self.is_alpha(self.peek()) or (self.peek() == '.' and self.peek_next().isdigit()):
            while self.is_alphanumeric(self.peek()) or (self.peek() == '.' and self.peek_next().isdigit()):
                self.advance()
            self.error_handler.report_invalid_number(self.lexema_actual(), self.linea,
                                                     self.col_inicio, self.inicio)
            return

        texto = self.lexema_actual()
        if len(texto) > 1 and texto[0] == '0' and texto[1].isdigit():
            self.error_handler.report_leading_zeros(texto, self.linea, self.col_inicio, self.inicio)
        self.add_token(TokenType.NUMERO, float(texto) if '.' in texto else int(texto))

    def identifier(self):
        while self.is_alphanumeric(self.peek()):
            self.advance()
        texto = self.lexema_actual()
        if len(texto) > ErrorHandler.MAX_LONGITUD_ID:
            self.error_handler.report_long_identifier(texto, self.linea, self.col_inicio, self.inicio)

        minus = texto.lower()
        if minus in KEYWORDS:
            self.add_token(KEYWORDS[minus])
        elif minus in COLORS:
            self.add_token(TokenType.COLOR, minus)
        elif minus in DIRECTIONS:
            self.add_token(TokenType.DIRECCION, minus)
        else:
            self.add_token(TokenType.ID)

    # ------------------------------------------------------------------
    # Utilidades de lectura
    # ------------------------------------------------------------------
    def is_at_end(self) -> bool:
        return self.actual >= len(self.fuente)

    def advance(self) -> str:
        c = self.fuente[self.actual]
        self.actual += 1
        self.columna += 1
        self.posicion = self.actual
        return c

    def peek(self) -> str:
        return '\0' if self.is_at_end() else self.fuente[self.actual]

    def peek_next(self) -> str:
        return '\0' if self.actual + 1 >= len(self.fuente) else self.fuente[self.actual + 1]

    def match(self, esperado: str) -> bool:
        if self.is_at_end() or self.fuente[self.actual] != esperado:
            return False
        self.advance()
        return True

    def new_line(self):
        self.linea += 1
        self.columna = 1

    @staticmethod
    def is_alpha(c: str) -> bool:
        return c.isalpha() or c == '_'

    def is_alphanumeric(self, c: str) -> bool:
        return self.is_alpha(c) or c.isdigit()

    def lexema_actual(self) -> str:
        return self.fuente[self.inicio:self.actual]

    def add_token(self, tipo: TokenType, literal=None):
        lexema = self.lexema_actual()
        # El token de NUEVA_LINEA se registra en la línea donde aparece
        self.tokens.append(Token(tipo, lexema, literal, self.linea, self.col_inicio))
