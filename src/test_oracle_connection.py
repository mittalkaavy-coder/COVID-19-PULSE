
import os

import oracledb

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


def get_oracle_config() -> tuple[str, str, str]:
    """Read Oracle connection settings strictly from environment variables."""
    username = os.environ.get("ORACLE_USER")
    password = os.environ.get("ORACLE_PASSWORD")
    dsn = os.environ.get("ORACLE_DSN")

    missing = [
        name
        for name, value in (
            ("ORACLE_USER", username),
            ("ORACLE_PASSWORD", password),
            ("ORACLE_DSN", dsn),
        )
        if not value
    ]
    if missing:
        raise ValueError(
            f"Missing required Oracle environment variables: {', '.join(missing)}"
        )
    return username, password, dsn


def main() -> None:
    print("Connecting to Oracle FreeSQL...")
    username, password, dsn = get_oracle_config()

    try:
        connection = oracledb.connect(
            user=username,
            password=password,
            dsn=dsn,
        )

        cursor = connection.cursor()
        cursor.execute("SELECT USER, SYSDATE FROM DUAL")
        result = cursor.fetchone()

        print("Connection successful!")
        print("Schema:", result[0])
        print("Database date:", result[1])

        cursor.close()
        connection.close()

    except Exception as error:
        print("Connection failed:", error)


if __name__ == "__main__":
    main()
