from flask import Flask, render_template, request, redirect, url_for, jsonify
from pymongo import MongoClient
from bson.objectid import ObjectId
from datetime import datetime, timezone
from pathlib import Path
import os

from backup.backup import create_backup
from backup.restore import restore_backup
from backup.verify import verify_backup


def create_app():
    app = Flask(__name__)

    mongo_uri = os.environ.get(
        "MONGO_URI",
        "mongodb://localhost:27017/"
    )

    database_name = os.environ.get(
        "DATABASE_NAME",
        "taskdb"
    )

    client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
    db = client[database_name]

    tasks_collection = db["tasks"]
    recovery_db = client[f"{database_name}_recovery"]
    recovery_collection = recovery_db["recovery_state"]

    client.admin.command("ping")

    def save_recovery_snapshot():
        """Create and verify a backup after an intentional app change."""

        if app.config.get("TESTING"):
            return

        current_count = tasks_collection.count_documents({})

        try:
            backup_file = create_backup()

            if not verify_backup(backup_file):
                raise RuntimeError("Backup verification failed")

            recovery_collection.update_one(
                {"_id": "tasks"},
                {
                    "$set": {
                        "expected_count": current_count,
                        "backup_file": str(Path(backup_file).resolve()),
                        "updated_at": datetime.now(timezone.utc)
                    }
                },
                upsert=True
            )

            print("Recovery snapshot saved successfully.")

        except (Exception, SystemExit) as error:
            # Do not use an old backup to undo an intentional change.
            recovery_collection.update_one(
                {"_id": "tasks"},
                {
                    "$set": {
                        "expected_count": current_count,
                        "backup_file": None,
                        "updated_at": datetime.now(timezone.utc)
                    }
                },
                upsert=True
            )

            print(f"WARNING: Could not create a verified snapshot: {error}")

    def check_and_recover():
        """Detect unexpected deletion and restore the last verified snapshot."""

        if app.config.get("TESTING"):
            return False

        state = recovery_collection.find_one({"_id": "tasks"})

        # First run: establish a baseline and backup existing data.
        if state is None:
            save_recovery_snapshot()
            return False

        expected_count = state.get("expected_count", 0)
        actual_count = tasks_collection.count_documents({})

        if actual_count >= expected_count:
            return False

        print("WARNING: Unexpected data loss detected!")

        backup_file = state.get("backup_file")

        if not backup_file or not Path(backup_file).is_file():
            print("ERROR: No valid recovery backup is available.")
            return False

        try:
            if not verify_backup(backup_file):
                print("ERROR: Recovery backup verification failed.")
                return False

            print("Starting automatic disaster recovery...")

            if not restore_backup(backup_file):
                print("ERROR: Automatic restoration failed.")
                return False

            restored_count = tasks_collection.count_documents({})

            if restored_count < expected_count:
                print("ERROR: Restored record count is below expected count.")
                return False

            recovery_collection.update_one(
                {"_id": "tasks"},
                {
                    "$set": {
                        "last_recovery": datetime.now(timezone.utc),
                        "recovery_status": "successful"
                    }
                }
            )

            print("AUTOMATIC RECOVERY SUCCESSFUL!")
            return True

        except (Exception, SystemExit) as error:
            print(f"Automatic recovery error: {error}")
            return False

    @app.route("/")
    def home():
        recovered = check_and_recover()

        tasks = list(tasks_collection.find().sort("_id", -1))

        return render_template(
            "index.html",
            tasks=tasks,
            recovered=recovered
        )

    @app.route("/add", methods=["POST"])
    def add_task():
        task_name = request.form.get("task", "").strip()

        if task_name:
            tasks_collection.insert_one({
                "task": task_name
            })

            save_recovery_snapshot()

        return redirect(url_for("home"))

    @app.route("/delete/<task_id>", methods=["POST"])
    def delete_task(task_id):
        try:
            result = tasks_collection.delete_one({
                "_id": ObjectId(task_id)
            })

            if result.deleted_count:
                save_recovery_snapshot()

        except Exception:
            return "Invalid task ID", 400

        return redirect(url_for("home"))

    @app.route("/health")
    def health():
        try:
            client.admin.command("ping")
            recovered = check_and_recover()

            return jsonify({
                "status": "healthy",
                "database": database_name,
                "automatic_recovery": recovered
            }), 200

        except Exception:
            return jsonify({
                "status": "unhealthy"
            }), 500

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )