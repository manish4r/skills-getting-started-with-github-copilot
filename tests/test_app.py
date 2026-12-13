from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture(autouse=True)
def restore_activities():
    original_activities = deepcopy(activities)
    yield
    activities.clear()
    activities.update(original_activities)


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_get_activities_returns_all_activities(client):
    # Arrange
    activities.clear()
    activities["Test Activity"] = {
        "description": "Test description",
        "schedule": "Mondays, 3:00 PM",
        "max_participants": 10,
        "participants": ["student@mergington.edu"],
    }

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == activities


def test_signup_registers_participant(client):
    # Arrange
    activities["Test Activity"] = {
        "description": "Test description",
        "schedule": "Mondays, 3:00 PM",
        "max_participants": 10,
        "participants": [],
    }
    email = "student@mergington.edu"

    # Act
    response = client.post(
        "/activities/Test%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {email} for Test Activity"
    }
    assert activities["Test Activity"]["participants"] == [email]


def test_signup_rejects_duplicate_participant(client):
    # Arrange
    email = "student@mergington.edu"
    activities["Test Activity"] = {
        "description": "Test description",
        "schedule": "Mondays, 3:00 PM",
        "max_participants": 10,
        "participants": [email],
    }

    # Act
    response = client.post(
        "/activities/Test%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {
        "detail": "Student is already signed up for this activity"
    }
    assert activities["Test Activity"]["participants"] == [email]


def test_signup_returns_not_found_for_unknown_activity(client):
    # Arrange
    email = "student@mergington.edu"

    # Act
    response = client.post(
        "/activities/Unknown%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_unregister_removes_participant(client):
    # Arrange
    email = "student@mergington.edu"
    activities["Test Activity"] = {
        "description": "Test description",
        "schedule": "Mondays, 3:00 PM",
        "max_participants": 10,
        "participants": [email],
    }

    # Act
    response = client.delete(
        "/activities/Test%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from Test Activity"
    }
    assert activities["Test Activity"]["participants"] == []


def test_unregister_returns_not_found_for_missing_participant(client):
    # Arrange
    email = "student@mergington.edu"
    activities["Test Activity"] = {
        "description": "Test description",
        "schedule": "Mondays, 3:00 PM",
        "max_participants": 10,
        "participants": [],
    }

    # Act
    response = client.delete(
        "/activities/Test%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {
        "detail": "Student is not signed up for this activity"
    }
    assert activities["Test Activity"]["participants"] == []


def test_unregister_returns_not_found_for_unknown_activity(client):
    # Arrange
    email = "student@mergington.edu"

    # Act
    response = client.delete(
        "/activities/Unknown%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
