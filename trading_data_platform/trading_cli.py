from __future__ import annotations

import argparse

from scripts.init_db import main as init_db
from scripts.run_pipeline import main as run_pipeline
from scripts.smoke_test import main as smoke_test


def main():
    parser = argparse.ArgumentParser(description="Trading Data Platform CLI")
    parser.add_argument("command", choices=["init", "run", "test"], help="command to execute")
    args = parser.parse_args()

    if args.command == "init":
        init_db()
    elif args.command == "run":
        run_pipeline()
    elif args.command == "test":
        smoke_test()


if __name__ == "__main__":
    main()
