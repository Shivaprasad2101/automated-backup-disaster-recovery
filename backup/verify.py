
import os
import subprocess
import sys
from pathlib import Path

MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://localhost:27017/"
)


def verify_backup(backup_file):
    backup_path = Path(backup_file)

    if not backup_path.is_file():
        print("ERROR: Backup file does not exist.")
        raise SystemExit(1)

    if backup_path.stat().st_size == 0:
        print("ERROR: Backup file is empty.")
        raise SystemExit(1)

    command = [
        "mongorestore",
        f"--uri={MONGO_URI}",
        f"--archive={backup_path.resolve()}",
        "--gzip",
        "--dryRun",
        "--verbose"
    ]

    try:
        print("Verifying MongoDB backup...")

        subprocess.run(command, check=True)

        print("Backup verification successful!")
        return True

    except FileNotFoundError:
        print("ERROR: mongorestore is not installed or not in PATH.")
        return False

    except subprocess.CalledProcessError as error:
        print(f"Backup verification failed: {error}")
        return False


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(
            "Usage: python -m backup.verify "
            "backups/backup-file.archive.gz"
        )
        sys.exit(1)

    success = verify_backup(sys.argv[1])
    sys.exit(0 if success else 1)
