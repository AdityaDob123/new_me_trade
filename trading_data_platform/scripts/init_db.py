from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.core.db import get_conn
from app.warehouse.schema import create_tables


def main():
    with get_conn() as conn:
        create_tables(conn)
    print("✅ Database tables created successfully.")


if __name__ == "__main__":
    main()
