"""Punto de entrada.

Uso:
    python main.py            # menú interactivo
    python main.py demo       # demostración del CRUD con 3 destinos ficticios
    python main.py list       # lista los destinos guardados (prueba de persistencia)
    python main.py seed       # carga los datos de ejemplo completos (sql/seed.sql)
El motor se elige con DB_ENGINE=sqlite|mysql en el archivo .env.
"""
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from viajes.app import build_services  # noqa: E402
from viajes.domain.errors import AppError  # noqa: E402
from viajes.presentation.cli import DestinationMenu, format_destination_table  # noqa: E402
from viajes.presentation.demo import run_demo  # noqa: E402


def main(argv):
    Path("logs").mkdir(exist_ok=True)
    logging.basicConfig(filename="logs/app.log", level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s %(message)s")
    command = argv[1] if len(argv) > 1 else "menu"
    try:
        db, destination_service, city_service = build_services()
    except AppError as error:
        print(f"Error: {error}")
        return 1
    try:
        if command == "menu":
            DestinationMenu(destination_service, city_service).run()
        elif command == "demo":
            run_demo(destination_service, city_service)
        elif command == "list":
            print(format_destination_table(destination_service.list_destinations()))
        elif command == "seed":
            db.load_seed()
            print("Datos de ejemplo cargados")
        else:
            print("Comando no válido. Use: menu, demo, list o seed")
            return 2
    except AppError as error:
        print(f"Error: {error}")
        return 1
    finally:
        db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
