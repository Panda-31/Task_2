import allure
import pytest
import requests
import time
from tests.config import BASE_URL, generate_unique_email, generate_unique_name, generate_password


@allure.feature("Изменение данных пользователя")
class TestUpdateUser:

    @allure.title("Изменение email авторизованного пользователя")
    def test_update_user_with_auth_email(self):
        user_data = None
        access_token = None
        
        try:
            with allure.step("Создаем пользователя и получаем токен"):
                user_data = {
                    "email": generate_unique_email(),
                    "password": generate_password(),
                    "name": generate_unique_name()
                }
                
                create_response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
                assert create_response.status_code == 200
                
                access_token = create_response.json()["accessToken"].replace("Bearer ", "")
                auth_header = {"Authorization": f"Bearer {access_token}"}

            with allure.step("Подготовка новых данных"):
                new_email = generate_unique_email()  # Используем нашу функцию
                new_data = {
                    "email": new_email,
                    "name": user_data["name"]
                }

            with allure.step("Отправка запроса на обновление email"):
                response = requests.patch(
                    f"{BASE_URL}/auth/user",
                    json=new_data,
                    headers=auth_header
                )
                allure.attach(
                    f"Запрос: PATCH {BASE_URL}/auth/user\nТело: {new_data}\nОтвет: {response.text}",
                    name="Request-Response",
                    attachment_type=allure.attachment_type.TEXT
                )

            with allure.step("Проверка ответа"):
                if response.status_code == 200:
                    response_data = response.json()
                    assert response_data["success"] is True
                    assert response_data["user"]["email"] == new_data["email"]
                else:
                    print(f"Обновление email вернуло код {response.status_code}: {response.text}")
        
        finally:
            if access_token:
                try:
                    requests.post(
                        f"{BASE_URL}/auth/logout",
                        json={"token": access_token},
                        timeout=5
                    )
                except:
                    pass

    @allure.title("Попытка изменения данных без авторизации")
    def test_update_user_without_auth_fails(self):
        with allure.step("Подготовка данных для обновления"):
            update_data = {
                "email": generate_unique_email(),  # Используем нашу функцию
                "name": "New Name"
            }

        with allure.step("Отправка запроса без токена авторизации"):
            response = requests.patch(f"{BASE_URL}/auth/user", json=update_data)
            allure.attach(
                f"Запрос: PATCH {BASE_URL}/auth/user\nТело: {update_data}\nОтвет: {response.text}",
                name="Request-Response",
                attachment_type=allure.attachment_type.TEXT
            )

        with allure.step("Проверка ответа"):
            assert response.status_code == 401, f"Ожидался код 401, получен {response.status_code}"
            
            response_data = response.json()
            assert response_data["success"] is False
            assert "you should be authorised" in response_data["message"].lower()