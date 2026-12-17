
import os
import subprocess
import sys
from pathlib import Path

MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://localhost:27017/"
)

DATABASE_NAME = os.getenv("DATABASE_NAME", "taskdb")


def restore_backup(backup_file):
    backup_path = Path(backup_file)

    if not backup_path.is_file():
        print("ERROR: Backup file does not exist.")
        return False

    command = [
        "mongorestore",
        f"--uri={MONGO_URI}",
        f"--archive={backup_path.resolve()}",
        "--gzip",
        "--nsInclude=" + DATABASE_NAME + ".*",
        "--drop"
    ]

    print("Starting database restoration...")

    try:
        subprocess.run(command, check=True)

        print("Database restored successfully!")
        return True

    except FileNotFoundError:
        print("ERROR: mongorestore is not installed or not in PATH.")

    except subprocess.CalledProcessError as error:
        print(f"Restoration failed: {error}")

    return False


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(
            "Usage: python -m backup.restore "
            "backups/backup-file.archive.gz"
        )
        sys.exit(1)

    success = restore_backup(sys.argv[1])
    sys.exit(0 if success else 1)
