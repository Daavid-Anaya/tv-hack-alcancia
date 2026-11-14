"""Ejemplo mínimo de uso del backend desde Python, sin IA y sin datos licenciados.

Uso:
    uv run python examples/ejemplo_programatico.py [carpeta_de_trabajo]

1. Crea el fixture SINTÉTICO (3 acciones inventadas, DFF constante, índice "KN" inventado).
2. Valida y corre el backtest con `pensionadas.api`.
3. Lee `resultados.json` como lo haría un frontend (sin recalcular nada).
Con datos reales basta pasar la ruta del YAML, p. ej. config/tavan_historico_2015_ema.yaml.
"""

import json
import pathlib
import sys
import tempfile

from pensionadas import api, ejemplo_sintetico


def main() -> None:
    """Corre el ejemplo e imprime el resumen que vería un frontend."""
    carpeta = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(tempfile.mkdtemp(prefix="pensionadas_"))
    configuracion = ejemplo_sintetico.crear(carpeta / "fixture")
    for validacion in api.validar(configuracion):
        print(f"[{validacion['estado']}] {validacion['control']}")
    resultado = api.correr(configuracion, carpeta / "reports")
    documento = json.loads(resultado.ruta_json.read_text(encoding="utf-8"))
    print(f"run_id {documento['run_id']}  schema {documento['schema_version']}")
    for fila in documento["resumen"]:
        print(f"{fila['serie']:<50} CAGR {fila['cagr']:.2%}  Sharpe {fila['sharpe']:.2f}  DD {fila['drawdown_maximo']:.2%}")
    for fila in documento["cumplimiento"]:
        print(f"{fila['id']} {fila['estado']:<18} {fila['requisito']}")
    print(f"HTML: {resultado.ruta_html}")


if __name__ == "__main__":
    main()
