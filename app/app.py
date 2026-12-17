
from flask import Flask, render_template, request, redirect, url_for, jsonify
from pymongo import MongoClient
from bson.objectid import ObjectId
import os


def create_app():
    app = Flask(__name__)

    # MongoDB configuration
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

    # Check MongoDB connection
    client.admin.command("ping")

    @app.route("/")
    def home():
        tasks = list(tasks_collection.find().sort("_id", -1))
        return render_template("index.html", tasks=tasks)

    @app.route("/add", methods=["POST"])
    def add_task():
        task_name = request.form.get("task", "").strip()

        if task_name:
            tasks_collection.insert_one({
                "task": task_name
            })

        return redirect(url_for("home"))

    @app.route("/delete/<task_id>", methods=["POST"])
    def delete_task(task_id):
        try:
            tasks_collection.delete_one({
                "_id": ObjectId(task_id)
            })
        except Exception:
            return "Invalid task ID", 400

        return redirect(url_for("home"))

    @app.route("/health")
    def health():
        try:
            client.admin.command("ping")
            return jsonify({
                "status": "healthy",
                "database": database_name
            }), 200
        except Exception:
            return jsonify({
                "status": "unhealthy"
            }), 500

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(host="0.0.0.0", port=5000, debug=False)
