import time
import requests

from conftest import BASE_URL, create_order


def test_protected_endpoint_without_token():
    response = requests.get(f"{BASE_URL}/api/profile", timeout=5)

    assert response.status_code in (401, 403)


def test_protected_endpoint_with_wrong_token():
    response = requests.get(
        f"{BASE_URL}/api/profile",
        headers={"Authorization": "Bearer wrong-token-123"},
        timeout=5,
    )

    assert response.status_code == 401


def test_protected_endpoint_with_correct_token(user_a):
    response = requests.get(
        f"{BASE_URL}/api/profile", headers=user_a["headers"], timeout=5
    )

    assert response.status_code == 200
    assert response.json()["username"] == user_a["username"]


def test_token_without_required_rights(user_a):
    response = requests.get(
        f"{BASE_URL}/api/admin/orders", headers=user_a["headers"], timeout=5
    )

    assert response.status_code == 403


def test_expired_token(user_a):
    token = requests.post(
        f"{BASE_URL}/api/login",
        json={
            "username": user_a["username"],
            "password": user_a["password"],
            "ttl_seconds": 1,
        },
        timeout=5,
    ).json()["token"]
    time.sleep(1.5)

    response = requests.get(
        f"{BASE_URL}/api/profile",
        headers={"Authorization": "Bearer " + token},
        timeout=5,
    )

    assert response.status_code == 401


def test_users_read_own_orders(user_a, user_b):
    for user in (user_a, user_b):
        order = create_order(user)
        response = requests.get(
            f"{BASE_URL}/api/orders/{order['id']}",
            headers=user["headers"],
            timeout=5,
        )

        assert response.status_code == 200
        assert response.json()["id"] == order["id"]


def test_user_cannot_access_another_users_order(user_a, user_b):
    order_b = create_order(user_b)
    response = requests.get(
        f"{BASE_URL}/api/orders/{order_b['id']}",
        headers=user_a["headers"],
        timeout=5,
    )

    assert response.status_code in (403, 404)
    assert "items" not in response.json()

    order_a = create_order(user_a)
    response = requests.patch(
        f"{BASE_URL}/api/orders/{order_a['id']}",
        headers=user_b["headers"],
        json={"status": "cancelled"},
        timeout=5,
    )

    assert response.status_code in (403, 404)
    order_a = requests.get(
        f"{BASE_URL}/api/orders/{order_a['id']}",
        headers=user_a["headers"],
        timeout=5,
    ).json()
    assert order_a["status"] == "created"


def test_profile_response_does_not_expose_password(user_a):
    response = requests.get(
        f"{BASE_URL}/api/profile", headers=user_a["headers"], timeout=5
    )

    data = response.json()

    assert "password" not in data
    assert "token" not in data
    assert user_a["password"] not in response.text
