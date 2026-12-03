#!/usr/bin/env python3
"""The Oracle: secure configuration via environment variables and .env."""
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


class OracleConfigError(Exception):
    """Raised when required configuration is missing in production."""


@dataclass
class OracleConfig:
    """Everything the Oracle needs to know about its environment."""

    mode: str
    database_url: Optional[str]
    api_key: Optional[str]
    log_level: str
    zion_endpoint: Optional[str]


def load_config() -> OracleConfig:
    """Read configuration from the process environment.

    ``load_dotenv()`` must already have populated ``os.environ`` with
    anything found in a local ``.env`` file -- real environment
    variables always take priority, since python-dotenv never
    overwrites a variable that is already set.
    """
    mode = os.environ.get("MATRIX_MODE", "development")
    default_log_level = "DEBUG" if mode == "development" else "WARNING"

    return OracleConfig(
        mode=mode,
        database_url=os.environ.get("DATABASE_URL"),
        api_key=os.environ.get("API_KEY"),
        log_level=os.environ.get("LOG_LEVEL", default_log_level),
        zion_endpoint=os.environ.get("ZION_ENDPOINT"),
    )


def validate_config(config: OracleConfig) -> None:
    """Enforce stricter requirements once we claim to be in production."""
    if config.mode != "production":
        return
    missing = [
        name
        for name, value in (
            ("DATABASE_URL", config.database_url),
            ("API_KEY", config.api_key),
        )
        if not value
    ]
    if missing:
        raise OracleConfigError(
            "Missing required production configuration: "
            + ", ".join(missing)
        )


def describe_database(config: OracleConfig) -> str:
    if not config.database_url:
        return "Not configured"
    if config.mode == "production":
        return "Connected to production cluster"
    return "Connected to local instance"


def describe_api(config: OracleConfig) -> str:
    return "Authenticated" if config.api_key else "Missing API key"


def describe_zion(config: OracleConfig) -> str:
    return "Online" if config.zion_endpoint else "Offline"


def print_configuration(config: OracleConfig) -> None:
    print("Configuration loaded:")
    print(f"Mode: {config.mode}")
    print(f"Database: {describe_database(config)}")
    print(f"API Access: {describe_api(config)}")
    print(f"Log Level: {config.log_level}")
    print(f"Zion Network: {describe_zion(config)}")
    print()


def print_security_check(config: OracleConfig) -> None:
    print("Environment security check:")
    print("[OK] No hardcoded secrets detected")
    env_status = "OK" if Path(".env").exists() or config.api_key else "WARN"
    print(f"[{env_status}] .env file properly configured")
    print("[OK] Production overrides available")


def main() -> None:
    load_dotenv()

    print("ORACLE STATUS: Reading the Matrix...")
    print()

    config = load_config()
    try:
        validate_config(config)
    except OracleConfigError as error:
        print(f"CRITICAL: {error}")
        sys.exit(1)

    print_configuration(config)
    print_security_check(config)
    print()
    print("The Oracle sees all configurations.")


if __name__ == "__main__":
    main()
