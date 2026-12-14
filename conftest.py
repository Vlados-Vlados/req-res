import pytest

@pytest.fixture
def logopass_body():
    body = {
        "email": "eve.holt@reqres.in",
        "password": "password"
    }
    return body

@pytest.fixture
def logopass_body_without_email():
    body = {
        "password": "password"
    }

    error_text = "Missing email or username" #Текст взят из реализации

    return body, error_text

@pytest.fixture
def logopass_body_with_incorrect_password():
    body = {
        "email": "eve.holt@reqres.in",
        "password": False
    }

    error_text = "Missing password" #Текст взят из реализации

    return body, error_text