import uuid
import pytest
import requests

from conftest import BASE_URL


def test_request_has_timeout():
    try:
        response = requests.get(f"{BASE_URL}/api/products", timeout=3)

        assert response.status_code < 500

    except requests.exceptions.Timeout:
        pass


def test_slow_response_raises_timeout():
    with pytest.raises(requests.exceptions.Timeout):
        requests.get(f"{BASE_URL}/api/slow?delay=3", timeout=1)


def test_repeated_order_is_not_duplicated(user_a):
    headers = dict(user_a["headers"])
    headers["Idempotency-Key"] = uuid.uuid4().hex
    body = {"items": [{"product_id": 5, "quantity": 1}]}

    first = requests.post(
        f"{BASE_URL}/api/orders", json=body, headers=headers, timeout=5
    )
    second = requests.post(
        f"{BASE_URL}/api/orders", json=body, headers=headers, timeout=5
    )

    assert second.json() == first.json()
    orders = requests.get(
        f"{BASE_URL}/api/orders", headers=user_a["headers"], timeout=5
    ).json()
    assert len(orders) == 1


def test_temporary_error_is_retried():
    url = f"{BASE_URL}/api/unstable?fail=2&key={uuid.uuid4().hex}"
    for attempt in range(3):
        response = requests.get(url, timeout=5)
        if response.status_code != 503:
            break

    assert response.status_code == 200
    assert attempt == 2
