# Analizador léxico con módulo de gestión de errores

Práctica U2 A3 (sesión del 28 de septiembre).

| Archivo | Contenido |
|---|---|
| `error_types.py` | Enumeradores `NivelError` y `FaseError`; clases `ErrorCode` y `CompilerError`; diccionarios `ERRORES_LEXICOS`, `ERRORES_SINTACTICOS`, `ERRORES_SEMANTICOS` |
| `error_handler.py` | `ErrorHandler`: listas de errores y advertencias, banderas `has_errores` / `has_warnings` / `has_fatal`, error fatal (`FatalError`, límite de errores) y métodos `report`, `report_unknown_char`, `report_unterminated_string`, `report_invalid_number`, `report_unterminated_comment`, … |
| `error_reporter.py` | `ErrorReporter`: extrae la línea del código, conserva los tabuladores y coloca el puntero `^` en la columna exacta |
| `Scanner.py` | Recibe el `error_handler` por inyección y reporta las anomalías léxicas en lugar de lanzar excepciones |
| `Token.py`, `TokenTypes.py` | Token con validadores y catálogo de tipos |
| `main.py` | Integración: manejador → Scanner → tokens → reporte con contexto → validación del estado |

## Ejecutar

```bash
python main.py              # ejemplo con errores (termina con código 1)
python main.py --correcto   # ejemplo sin errores (termina con código 0)
python main.py archivo.psc  # analizar un archivo
```

La salida del ejemplo con errores está en `salida_ejemplo.txt`.
