import pytest
import requests
from api.api_client import login, register
import os
from dotenv import load_dotenv, find_dotenv

BASE_URL = "https://reqres.in"

class TestSession:
    @pytest.mark.positive
    def test_session_correct_api_key(self):  #перед первым запуском выполните в терминале команду `cp .env.example .env`, если вы этого еще не сделали
        load_dotenv(find_dotenv())

        session = requests.session()
        session.headers.update({'Content-Type': 'application/json', 'x-api-key': os.getenv('MANAGE_KEY')}) #для проверяемого эндпоинта по документации используется именно MANAGE_KEY из личного кабинета reqres
        user_id = None
        try:
            payload = {"email": "alice@example.com"}
            r1 = session.post(f"{BASE_URL}/api/app-users", json=payload, timeout=5) #создание пользователя
            assert r1.status_code in (200, 201) #В случае если этот пользователь уже создан, возвращается 201. В данном сценарии и 200 и 201 проходят проверку, тк это подготовка к основной проверке
            assert r1.json()["data"]["id"]

            user_id = r1.json()["data"]["id"]

            r2 = session.post(f"{BASE_URL}/api/app-users/{user_id}/sessions/simulate", timeout=5) #запуск сессии пользователя без аутентификации
            assert r2.status_code == 200
            assert r2.json()["data"]["session_token"]

            session_token = r2.json()["data"]["session_token"]
            auth_headers = {"Authorization": f"Bearer {session_token}", "x-api-key": None}
            r3 = session.get(f"{BASE_URL}/app/collections/products/records", headers=auth_headers, timeout=5) #основной проверяемый эндпоинт, требующий сессии пользователя и x-api-key: manage key
            assert r3.status_code == 200
            assert r3.json()
            assert r3.json()["meta"]
        finally:
            if not user_id:
                re = session.get(f"{BASE_URL}/api/app-users", timeout=5)
                if re.status_code == 200:
                    user_id = re.json()["data"][0]["id"] #если

            if user_id: session.delete(f"{BASE_URL}/api/app-users/{user_id}", timeout=5)

    @pytest.mark.negative
    def test_session_incorrect_api_key(self):
        session = requests.session()
        session.headers.update({'Content-Type': 'application/json', 'x-api-key': 'INCORRECT_KEY'})
        payload = {"email": "alice@example.com"}
        r1 = session.post(f"{BASE_URL}/api/app-users", json=payload, timeout=5)
        assert r1.status_code == 403 #Статус взят из реализации
        assert r1.json()["error"] == "invalid_api_key" #Текст взят из реализации
        assert r1.json()["message"] == "This API key is not recognized or has been revoked." #Текст взят из реализации
        #При отправке запроса с невалидным x-api-key записи не создаются, очистка не требуется


class TestLogin:
    @pytest.mark.positive
    def test_login(self, logopass_body):
        r = login(logopass_body)

        assert r.status_code == 200
        assert r.json()["token"]


    @pytest.mark.negative
    def test_login_without_email(self, logopass_body_without_email):
        r = login(logopass_body_without_email[0])

        assert r.status_code == 400
        assert r.json()["error"] == logopass_body_without_email[1]


    @pytest.mark.negative
    def test_login_incorrect_password(self, logopass_body_with_incorrect_password):
        r = login(logopass_body_with_incorrect_password[0])

        assert r.status_code == 400
        assert r.json()["error"] == logopass_body_with_incorrect_password[1]


class TestRegister:
    @pytest.mark.positive
    def test_register(self, logopass_body):
        r = register(logopass_body)

        assert r.status_code == 200
        assert r.json()["id"]
        assert r.json()["token"]

    @pytest.mark.negative
    def test_register_without_email(self, logopass_body_without_email):
        r = register(logopass_body_without_email[0])

        assert r.status_code == 400
        assert r.json()["error"] == logopass_body_without_email[1]

    @pytest.mark.negative
    def test_register_incorrect_password(self, logopass_body_with_incorrect_password):
        r = register(logopass_body_with_incorrect_password[0])

        assert r.status_code == 400
        assert r.json()["error"] == logopass_body_with_incorrect_password[1]

