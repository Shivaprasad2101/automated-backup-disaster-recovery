
import os
import subprocess
from datetime import datetime
from pathlib import Path

MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://localhost:27017/"
)

DATABASE_NAME = os.getenv("DATABASE_NAME", "taskdb")

BACKUP_DIR = Path("backups")


def create_backup():
    BACKUP_DIR.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    backup_file = BACKUP_DIR / (
        f"{DATABASE_NAME}_{timestamp}.archive.gz"
    )

    command = [
        "mongodump",
        f"--uri={MONGO_URI}",
        f"--db={DATABASE_NAME}",
        f"--archive={backup_file}",
        "--gzip"
    ]

    try:
        subprocess.run(command, check=True)

        if not backup_file.exists():
            raise RuntimeError("Backup archive is missing")

        if backup_file.stat().st_size == 0:
            raise RuntimeError("Backup archive is empty")

        print("Backup created successfully!")
        print(f"Backup location: {backup_file}")

        return backup_file

    except FileNotFoundError:
        print("ERROR: mongodump is not installed or not in PATH.")
        raise SystemExit(1)

    except subprocess.CalledProcessError as error:
        print(f"Backup failed: {error}")
        raise SystemExit(1)

    except RuntimeError as error:
        print(f"ERROR: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    create_backup()
