import allure
import pytest
import requests
import time
from tests.config import BASE_URL, generate_unique_email, generate_unique_name, generate_password


@allure.feature("Создание заказа")
class TestCreateOrder:

    @allure.title("Создание заказа с авторизацией и валидными ингредиентами")
    def test_create_order_with_auth_valid(self, get_valid_ingredients):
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

            with allure.step("Подготовка данных заказа"):
                order_data = {
                    "ingredients": get_valid_ingredients[:2]
                }

            with allure.step("Отправка запроса на создание заказа"):
                response = requests.post(
                    f"{BASE_URL}/orders",
                    json=order_data,
                    headers=auth_header
                )
                allure.attach(
                    f"Запрос: POST {BASE_URL}/orders\nТело: {order_data}\nОтвет: {response.text}",
                    name="Request-Response",
                    attachment_type=allure.attachment_type.TEXT
                )

            with allure.step("Проверка ответа"):
                assert response.status_code == 200, f"Ожидался код 200, получен {response.status_code}"
                
                response_data = response.json()
                assert response_data["success"] is True
                assert "name" in response_data
                assert "order" in response_data
        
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

    @allure.title("Создание заказа без авторизации")
    def test_create_order_without_auth(self, get_valid_ingredients):
        with allure.step("Подготовка данных заказа"):
            order_data = {
                "ingredients": get_valid_ingredients[:2]
            }

        with allure.step("Отправка запроса без авторизации"):
            response = requests.post(f"{BASE_URL}/orders", json=order_data)
            allure.attach(
                f"Запрос без авторизации: POST {BASE_URL}/orders\nТело: {order_data}\nОтвет: {response.text}",
                name="Request-Response-Unauth",
                attachment_type=allure.attachment_type.TEXT
            )
            
        with allure.step("Проверка ответа"):
            assert response.status_code == 200, f"Ожидался код 200, получен {response.status_code}"
            
            response_data = response.json()
            assert response_data["success"] is True
            assert "order" in response_data
            assert "name" in response_data

    @allure.title("Создание заказа без ингредиентов")
    def test_create_order_no_ingredients_fails(self):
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

            with allure.step("Подготовка пустого заказа"):
                order_data = {
                    "ingredients": []
                }

            with allure.step("Отправка запроса с пустым списком ингредиентов"):
                response = requests.post(
                    f"{BASE_URL}/orders",
                    json=order_data,
                    headers=auth_header
                )
                allure.attach(
                    f"Запрос с пустыми ингредиентами: POST {BASE_URL}/orders\nТело: {order_data}\nОтвет: {response.text}",
                    name="Request-Response-NoIngredients",
                    attachment_type=allure.attachment_type.TEXT
                )
                
            with allure.step("Проверка ответа"):
                assert response.status_code == 400, f"Ожидался код 400, получен {response.status_code}"
                
                response_data = response.json()
                assert response_data["success"] is False
                assert "ingredient ids must be provided" in response_data["message"].lower()
        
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

    @allure.title("Создание заказа с неверным хешем ингредиентов")
    def test_create_order_invalid_hash_fails(self, invalid_ingredient_hash):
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

            with allure.step("Подготовка данных с неверными хешами"):
                order_data = {
                    "ingredients": invalid_ingredient_hash
                }

            with allure.step("Отправка запроса с неверными хешами"):
                response = requests.post(
                    f"{BASE_URL}/orders",
                    json=order_data,
                    headers=auth_header
                )
                allure.attach(
                    f"Запрос с неверными хешами: POST {BASE_URL}/orders\nТело: {order_data}\nОтвет: {response.text}",
                    name="Request-Response-InvalidHash",
                    attachment_type=allure.attachment_type.TEXT
                )
                
            with allure.step("Проверка ответа"):
                assert response.status_code == 500, f"Ожидался код 500, получен {response.status_code}"
        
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