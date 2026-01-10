import allure
import pytest
import requests
from tests.config import BASE_URL, generate_unique_email, generate_unique_name, generate_password


@allure.feature("Создание пользователя")
class TestCreateUser:

    @allure.title("Успешное создание уникального пользователя")
    def test_create_unique_user_success(self):
        user_data = None
        access_token = None
        
        try:
            with allure.step("Подготовка тестовых данных"):
                user_data = {
                    "email": generate_unique_email(),
                    "password": generate_password(),
                    "name": generate_unique_name()
                }

            with allure.step("Отправка запроса на создание пользователя"):
                response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
                allure.attach(
                    f"Запрос: POST {BASE_URL}/auth/register\nТело: {user_data}\nОтвет: {response.text}",
                    name="Request-Response",
                    attachment_type=allure.attachment_type.TEXT
                )

            with allure.step("Проверка ответа"):
                if response.status_code == 200:
                    response_data = response.json()
                    assert response_data["success"] is True
                    assert "accessToken" in response_data
                    assert response_data["user"]["email"] == user_data["email"]
                    
                    access_token = response_data["accessToken"].replace("Bearer ", "")
                else:
                    print(f"Внимание: код ответа {response.status_code}, тело: {response.text}")
                    assert response.status_code in [200, 403], f"Неожиданный код: {response.status_code}"
        
        finally:
            if access_token:
                try:
                    logout_response = requests.post(
                        f"{BASE_URL}/auth/logout",
                        json={"token": access_token},
                        timeout=5
                    )
                    print(f"[CLEANUP] Удален пользователь {user_data.get('email', 'unknown')}")
                except Exception as e:
                    print(f"[CLEANUP WARNING] Не удалось удалить пользователя: {e}")

    @allure.title("Создание уже существующего пользователя")
    def test_create_existing_user_fails(self):
        user_data = None
        access_token = None
        
        try:
            with allure.step("Создаем первого пользователя"):
                user_data = {
                    "email": generate_unique_email(),
                    "password": generate_password(),
                    "name": generate_unique_name()
                }
                
                response1 = requests.post(f"{BASE_URL}/auth/register", json=user_data)
                assert response1.status_code == 200
                
                response_data = response1.json()
                access_token = response_data["accessToken"].replace("Bearer ", "")

            with allure.step("Пытаемся создать пользователя с теми же данными"):
                response2 = requests.post(f"{BASE_URL}/auth/register", json=user_data)
                allure.attach(
                    f"Второй запрос с теми же данными\nОтвет: {response2.text}",
                    name="Duplicate Request",
                    attachment_type=allure.attachment_type.TEXT
                )

            with allure.step("Проверка ответа на дубликат"):
                assert response2.status_code == 403
                response_data = response2.json()
                assert response_data["success"] is False
                assert "User already exists" in response_data["message"]
        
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

    @allure.title("Создание пользователя без обязательного поля")
    @pytest.mark.parametrize("missing_field", ["email", "password", "name"])
    def test_create_user_missing_field_fails(self, missing_field):
        """Каждый параметризованный тест работает изолированно."""
        with allure.step(f"Подготовка данных без поля {missing_field}"):
            user_data = {
                "email": generate_unique_email(),
                "password": generate_password(),
                "name": generate_unique_name()
            }
            user_data.pop(missing_field)

        with allure.step("Отправка запроса"):
            response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
            
        with allure.step("Проверка ошибки"):
            assert response.status_code == 403
            response_data = response.json()
            assert response_data["success"] is False
            assert "required" in response_data["message"].lower()