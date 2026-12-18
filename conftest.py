import secrets
import pytest
import requests

BASE_URL = "http://localhost:8000"


def create_user(prefix):
    username = prefix + "_" + secrets.token_hex(4)
    password = secrets.token_urlsafe(16)
    requests.post(
        BASE_URL + "/api/register",
        json={"username": username, "password": password},
        timeout=5,
    )
    token = requests.post(
        BASE_URL + "/api/login",
        json={"username": username, "password": password},
        timeout=5,
    ).json()["token"]
    return {
        "username": username,
        "password": password,
        "token": token,
        "headers": {"Authorization": "Bearer " + token},
    }


def create_order(user):
    return requests.post(
        BASE_URL + "/api/orders",
        headers=user["headers"],
        json={"items": [{"product_id": 4, "quantity": 1}]},
        timeout=5,
    ).json()


@pytest.fixture
def user_a():
    return create_user("user_a")


@pytest.fixture
def user_b():
    return create_user("user_b")
