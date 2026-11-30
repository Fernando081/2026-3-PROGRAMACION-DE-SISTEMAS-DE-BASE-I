"""
main.py
Punto de entrada y script de pruebas del analizador léxico.
Ejecutar:  python main.py
"""
from Scanner import Scanner
from Token import Token
from TokenTypes import KEYWORDS, TokenType

PROGRAMA = """\
inicio
    // Programa de prueba con todas las estructuras
    contador = 0;
    lista = [1, 2, 3];
    si (contador >= 0 y contador != 10) entonces
        escribir("positivo");
    sino
        escribir("negativo");
    fin_si
    mientras (contador < 5) hacer
        contador = contador + 1;
    fin_mientras
    para i desde 1 hasta 10 hacer
        total = (i * 2 - 1) / 3 % 2;
    fin_para
    repetir
        mover: derecha, rojo;
        contador = contador - 1;
    hasta (contador <= 0 o !verdadero)
    fin_repetir
    si (a == b) { x = 3.14; } fin_si
fin
"""

resultados = {"ok": 0, "fallo": 0}


def verificar(descripcion: str, condicion: bool) -> None:
    estado = "OK   " if condicion else "FALLO"
    resultados["ok" if condicion else "fallo"] += 1
    print(f"  [{estado}] {descripcion}")


def escanear(fuente: str):
    scanner = Scanner(fuente)
    return scanner.scan_tokens(), scanner.errors


def primer_token(fuente: str) -> Token:
    return escanear(fuente)[0][0]


def mostrar_tokens(tokens) -> None:
    print(f"{'TIPO':<15} {'LEXEMA':<15} LÍNEA  COL")
    print("-" * 42)
    for t in tokens:
        print(f"{t.type.name:<15} {t.lexeme!r:<15} {t.line:<6} {t.column}")


def prueba_operadores() -> None:
    print("\n1) Operadores aritméticos")
    casos = {"+": "is_plus", "-": "is_minus", "*": "is_multiply",
             "/": "is_divide", "%": "is_modulo"}
    for lexema, metodo in casos.items():
        t = primer_token(lexema)
        verificar(f"'{lexema}' -> {t.type.name}, {metodo}()",
                  getattr(t, metodo)() and t.is_arithmetic_operator() and t.is_operator())

    print("\n2) Operadores de comparación")
    casos = {"==": "is_equal", "!=": "is_not_equal", "<": "is_less",
             ">": "is_greater", "<=": "is_less_equal", ">=": "is_greater_equal"}
    for lexema, metodo in casos.items():
        tokens, _ = escanear(lexema)
        t = tokens[0]
        verificar(f"'{lexema}' -> {t.type.name}, {metodo}() (un solo token)",
                  getattr(t, metodo)() and t.is_comparison_operator() and len(tokens) == 2)

    print("\n3) Operadores lógicos")
    casos = {"y": "is_and", "o": "is_or", "!": "is_not"}
    for lexema, metodo in casos.items():
        t = primer_token(lexema)
        verificar(f"'{lexema}' -> {t.type.name}, {metodo}()",
                  getattr(t, metodo)() and t.is_logical_operator() and t.is_operator())

    t = primer_token("=")
    verificar("'=' es asignación y NO es operador de comparación",
              t.is_assignment() and not t.is_comparison_operator())


def prueba_simbolos() -> None:
    print("\n4) Delimitadores")
    casos = {",": "is_comma", ".": "is_dot", ";": "is_semicolon", ":": "is_colon"}
    for lexema, metodo in casos.items():
        t = primer_token(lexema)
        verificar(f"'{lexema}' -> {t.type.name}, {metodo}()",
                  getattr(t, metodo)() and t.is_delimiter() and not t.is_grouping())

    print("\n5) Símbolos de agrupación")
    casos = {"(": "is_left_paren", ")": "is_right_paren",
             "{": "is_left_brace", "}": "is_right_brace",
             "[": "is_left_bracket", "]": "is_right_bracket"}
    for lexema, metodo in casos.items():
        t = primer_token(lexema)
        verificar(f"'{lexema}' -> {t.type.name}, {metodo}()",
                  getattr(t, metodo)() and t.is_grouping() and not t.is_delimiter())

    tokens, _ = escanear("( ) { } [ ]")
    pares_ok = all(tokens[i + 1].closes(tokens[i]) for i in (0, 2, 4))
    verificar("Cada símbolo de cierre corresponde a su apertura", pares_ok)


def prueba_palabras_cierre() -> None:
    print("\n6) Palabras clave de cierre (diccionario y validadores)")
    casos = {
        "fin_si": (TokenType.FIN_SI, "is_endif"),
        "fin_mientras": (TokenType.FIN_MIENTRAS, "is_endwhile"),
        "fin_para": (TokenType.FIN_PARA, "is_endfor"),
        "fin_repetir": (TokenType.FIN_REPETIR, "is_endrepeat"),
    }
    for lexema, (tipo, metodo) in casos.items():
        verificar(f"KEYWORDS['{lexema}'] == TokenType.{tipo.name}", KEYWORDS.get(lexema) == tipo)
        t = primer_token(lexema)
        verificar(f"Scanner: '{lexema}' -> {t.type.name}, {metodo}(), is_block_end()",
                  t.type == tipo and getattr(t, metodo)() and t.is_block_end())

    t = primer_token("fin_sigue")
    verificar("'fin_sigue' es identificador, no cierre", t.is_identifier() and not t.is_block_end())


def prueba_integracion() -> None:
    print("\n7) Integración del Scanner con un programa completo")
    tokens, errores = escanear(PROGRAMA)
    verificar("Sin errores léxicos", not errores)
    verificar("Termina en EOF", tokens[-1].is_eof())

    # Balanceo de agrupación usando los validadores de Token
    pila = []
    balanceado = True
    for t in tokens:
        if t.is_opening_grouping():
            pila.append(t)
        elif t.is_closing_grouping():
            if not pila or not t.closes(pila.pop()):
                balanceado = False
    verificar("Paréntesis/llaves/corchetes balanceados", balanceado and not pila)

    # Cada estructura abierta debe cerrarse con su palabra clave de cierre
    aperturas = {"is_if": "is_endif", "is_while": "is_endwhile",
                 "is_for": "is_endfor", "is_repeat": "is_endrepeat"}
    for abre, cierra in aperturas.items():
        n_abre = sum(getattr(t, abre)() for t in tokens)
        n_cierra = sum(getattr(t, cierra)() for t in tokens)
        verificar(f"{abre}: {n_abre} apertura(s) / {cierra}: {n_cierra} cierre(s)",
                  n_abre == n_cierra > 0)

    t = next(t for t in tokens if t.is_number() and t.lexeme == "3.14")
    verificar("Número decimal 3.14 reconocido como un solo token", t.literal == 3.14)
    verificar("Color y dirección reconocidos",
              any(t.is_color() for t in tokens) and any(t.is_direction() for t in tokens))

    _, errores = escanear("x = 5 @ 3;")
    verificar("Carácter inválido '@' reportado como error", len(errores) == 1)

    print("\n   Resumen por categoría:")
    categorias = {
        "Aritméticos": Token.is_arithmetic_operator,
        "Comparación": Token.is_comparison_operator,
        "Lógicos": Token.is_logical_operator,
        "Delimitadores": Token.is_delimiter,
        "Agrupación": Token.is_grouping,
        "Cierre de bloque": Token.is_block_end,
    }
    for nombre, validador in categorias.items():
        encontrados = [t.lexeme for t in tokens if validador(t)]
        print(f"   {nombre:<17} {len(encontrados):>3}  {' '.join(encontrados)}")


def main() -> None:
    print("=" * 60)
    print(" ANALIZADOR LÉXICO - Programa de entrada")
    print("=" * 60)
    print(PROGRAMA)
    tokens, errores = escanear(PROGRAMA)
    mostrar_tokens(tokens)
    for e in errores:
        print("ERROR:", e)

    print("\n" + "=" * 60)
    print(" PRUEBAS DE VALIDADORES")
    print("=" * 60)
    prueba_operadores()
    prueba_simbolos()
    prueba_palabras_cierre()
    prueba_integracion()

    total = resultados["ok"] + resultados["fallo"]
    print(f"\nResultado: {resultados['ok']}/{total} pruebas correctas")


if __name__ == "__main__":
    main()
