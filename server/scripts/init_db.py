from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.config import get_settings  # noqa: E402
from app.db import initialise_database, make_engine  # noqa: E402


def main() -> None:
    settings = get_settings()
    engine = make_engine(settings)
    initialise_database(engine)
    print(f"Initialised relay database: {settings.database_url}")


if __name__ == "__main__":
    main()
