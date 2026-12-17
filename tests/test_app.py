import os
import pytest
from pymongo import MongoClient
from bs4 import BeautifulSoup

# Use a separate database for testing.
os.environ["MONGO_URI"] = "mongodb://localhost:27017/"
os.environ["DATABASE_NAME"] = "taskdb_test"

from app.app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True

    mongo = MongoClient("mongodb://localhost:27017/")
    db = mongo["taskdb_test"]
    db.tasks.delete_many({})

    with app.test_client() as test_client:
        yield test_client

    mongo.drop_database("taskdb_test")
    mongo.close()


def test_homepage(client):
    response = client.get("/")
    assert response.status_code == 200


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200

    data = response.get_json()
    assert data["status"] == "healthy"


def test_add_task(client):
    response = client.post(
        "/add",
        data={"task": "Jenkins testing task"},
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Jenkins testing task" in response.data


def test_delete_task(client):
    client.post(
        "/add",
        data={"task": "Task to delete"},
        follow_redirects=True
    )

    response = client.get("/")
    soup = BeautifulSoup(response.data, "html.parser")

    delete_form = None

    for form in soup.find_all("form"):
        if "/delete/" in form.get("action", ""):
            delete_form = form
            break

    assert delete_form is not None

    action = delete_form.get("action")
    response = client.post(action, follow_redirects=True)

    assert response.status_code == 200
    assert b"Task to delete" not in response.data