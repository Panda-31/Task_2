import allure
import pytest
import requests
import time

BASE_URL = "https://stellarburgers.education-services.ru/api"


@allure.feature("Получение заказов пользователя")
class TestGetUserOrders:

    @allure.title("Получение заказов авторизованного пользователя")
    def test_get_orders_with_auth_success(self):
        with allure.step("Создаем пользователя и получаем токен"):
            timestamp = int(time.time())
            user_data = {
                "email": f"orders_{timestamp}@test.com",
                "password": f"Password_{timestamp}",
                "name": f"Orders User {timestamp}"
            }
            
            create_response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
            assert create_response.status_code == 200
            
            access_token = create_response.json()["accessToken"].replace("Bearer ", "")
            auth_header = {"Authorization": f"Bearer {access_token}"}

        with allure.step("Отправка запроса на получение заказов"):
            response = requests.get(
                f"{BASE_URL}/orders",
                headers=auth_header
            )
            allure.attach(
                f"Запрос: GET {BASE_URL}/orders\nОтвет: {response.text}",
                name="Request-Response",
                attachment_type=allure.attachment_type.TEXT
            )

        with allure.step("Проверка ответа"):
            assert response.status_code == 200, f"Ожидался код 200, получен {response.status_code}"
            
            response_data = response.json()
            assert response_data["success"] is True
            assert "orders" in response_data
            assert isinstance(response_data["orders"], list)

    @allure.title("Попытка получения заказов без авторизации")
    def test_get_orders_without_auth_fails(self):
        with allure.step("Отправка запроса без авторизации"):
            response = requests.get(f"{BASE_URL}/orders")
            allure.attach(
                f"Запрос: GET {BASE_URL}/orders\nОтвет: {response.text}",
                name="Request-Response",
                attachment_type=allure.attachment_type.TEXT
            )

        with allure.step("Проверка ответа"):
            assert response.status_code == 401, f"Ожидался код 401, получен {response.status_code}"
            
            response_data = response.json()
            assert response_data["success"] is False
            assert "you should be authorised" in response_data["message"].lower()