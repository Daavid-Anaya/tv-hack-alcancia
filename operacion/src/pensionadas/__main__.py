"""`python -m pensionadas …`: misma CLI que el ejecutable `pensionadas` (útil si la política del sistema bloquea los .exe del entorno)."""

import sys

from pensionadas.cli import main

sys.exit(main())
