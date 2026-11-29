"""
Download current positions from IBKR TWS and store in Postgres.

Usage:
  op run --env-file=.env.dev -- uv run python scripts/download_positions.py --env dev
"""

import argparse
import os

from dotenv import load_dotenv

from src.db import get_engine
from src.services.position_sync_tws import (
    check_positions_tables_ready,
    sync_positions_with_ib,
)
from src.services.tws_connection import TwsConnection, connect_ib
from src.utils.env_vars import get_int_env


def load_env(env_name: str) -> None:
    env_file = f".env.{env_name}"
    if not os.path.exists(env_file):
        raise FileNotFoundError(f"{env_file} not found")
    load_dotenv(env_file)


def main():
    parser = argparse.ArgumentParser(description="Download IBKR positions to DB")
    parser.add_argument("--env", choices=["dev", "prod"], default="dev")
    args = parser.parse_args()

    load_env(args.env)

    engine = get_engine()
    check_positions_tables_ready(engine)

    conn = TwsConnection(host="127.0.0.1", port=get_int_env("BROKER_TWS_PORT", 7497), client_id=2)

    print(f"Connecting to TWS at {conn.host}:{conn.port} ...")
    try:
        with connect_ib(conn) as ib:
            saved_count = sync_positions_with_ib(engine=engine, ib=ib)
        print(f"Saved {saved_count} position(s) to database.")
    except Exception as e:
        print(f"Error: {e}")
        raise SystemExit(1) from e


if __name__ == "__main__":
    main()
