import allure
import pytest
import requests
import time

BASE_URL = "https://stellarburgers.education-services.ru/api"


@allure.feature("Логин пользователя")
class TestLoginUser:

    @allure.title("Успешный логин под существующим пользователем")
    def test_login_existing_user_success(self):
        with allure.step("Сначала создаем пользователя"):
            timestamp = int(time.time())
            user_data = {
                "email": f"login_{timestamp}@test.com",
                "password": f"Password_{timestamp}",
                "name": f"Login User {timestamp}"
            }
            
            create_response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
            assert create_response.status_code == 200

        with allure.step("Логинимся под созданным пользователем"):
            login_data = {
                "email": user_data["email"],
                "password": user_data["password"]
            }

            response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
            allure.attach(
                f"Запрос: POST {BASE_URL}/auth/login\nТело: {login_data}\nОтвет: {response.text}",
                name="Request-Response",
                attachment_type=allure.attachment_type.TEXT
            )

        with allure.step("Проверка ответа"):
            assert response.status_code == 200, f"Ожидался код 200, получен {response.status_code}"
            
            response_data = response.json()
            assert response_data["success"] is True
            assert "accessToken" in response_data
            assert response_data["user"]["email"] == user_data["email"]

    @allure.title("Логин с неверными учетными данными")
    def test_login_wrong_credentials_fails(self):
        with allure.step("Подготовка неверных данных"):
            wrong_credentials = {
                "email": "wrong_email@notexist.com",
                "password": "totally_wrong_password_12345"
            }

        with allure.step("Отправка запроса с неверными данными"):
            response = requests.post(f"{BASE_URL}/auth/login", json=wrong_credentials)
            allure.attach(
                f"Запрос: POST {BASE_URL}/auth/login\nТело: {wrong_credentials}\nОтвет: {response.text}",
                name="Request-Response",
                attachment_type=allure.attachment_type.TEXT
            )

        with allure.step("Проверка ответа"):
            assert response.status_code == 401, f"Ожидался код 401, получен {response.status_code}"
            
            response_data = response.json()
            assert response_data["success"] is False
            assert "email or password are incorrect" in response_data["message"].lower()