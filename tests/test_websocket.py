from starlette.websockets import WebSocketDisconnect


def test_websocket_connects_with_valid_username(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        joined = websocket.receive_json()

    assert joined == {"type": "joined", "room_id": "python", "username": "alice"}


def test_websocket_message_roundtrip(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        websocket.send_json({"type": "message", "text": "Hello"})

        message = websocket.receive_json()

    assert message == {
        "type": "message",
        "room_id": "python",
        "username": "alice",
        "text": "Hello",
    }


def test_two_clients_in_same_room_receive_same_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as alice:
        alice.receive_json()
        with client.websocket_connect("/ws/rooms/python?username=bob") as bob:
            alice.receive_json()
            bob.receive_json()

            alice.send_json({"type": "message", "text": "Team update"})

            alice_message = alice.receive_json()
            bob_message = bob.receive_json()

    expected = {
        "type": "message",
        "room_id": "python",
        "username": "alice",
        "text": "Team update",
    }
    assert alice_message == expected
    assert bob_message == expected


def test_different_rooms_do_not_receive_foreign_messages(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as python_socket:
        python_socket.receive_json()
        with client.websocket_connect("/ws/rooms/java?username=bob") as java_socket:
            java_socket.receive_json()

            python_socket.send_json({"type": "message", "text": "Only python room"})

            python_message = python_socket.receive_json()
            java_users = client.get("/rooms/java/users").json()

    assert python_message == {
        "type": "message",
        "room_id": "python",
        "username": "alice",
        "text": "Only python room",
    }
    assert java_users == {"room_id": "java", "users": ["bob"]}


def test_health_endpoint_respects_app_env_override(client, monkeypatch):
    monkeypatch.setenv("APP_ENV", "docker")

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "env": "docker"}


def test_too_long_message_returns_error(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        websocket.send_json({"type": "message", "text": "x" * 301})

        response = websocket.receive_json()

    assert response == {"type": "error", "detail": "Message is too long"}


def test_room_users_excludes_disconnected_user(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as websocket:
        websocket.receive_json()
        users_response = client.get("/rooms/python/users")
        assert users_response.json() == {"room_id": "python", "users": ["alice"]}

    users_response = client.get("/rooms/python/users")
    assert users_response.json() == {"room_id": "python", "users": []}


def test_websocket_rejects_blank_username(client):
    try:
        with client.websocket_connect("/ws/rooms/python?username=   "):
            pass
    except WebSocketDisconnect as exc:
        assert exc.code == 1008
    else:
        raise AssertionError("WebSocket connection should be rejected")
