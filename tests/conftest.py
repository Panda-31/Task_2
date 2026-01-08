import pytest
import requests
import time
from faker import Faker
import uuid

BASE_URL = "https://stellarburgers.education-services.ru/api"

fake = Faker()


@pytest.fixture
def unique_user_data():
    timestamp = int(time.time() * 1000)  
    unique_id = str(uuid.uuid4())[:8]    
    
    return {
        "email": f"test_user_{timestamp}_{unique_id}@test.com",
        "password": f"TestPassword_{timestamp}",
        "name": f"Test User {unique_id}"
    }


@pytest.fixture
def create_user_fixture():
    def _create_user(custom_data=None):
        timestamp = int(time.time() * 1000)
        unique_id = str(uuid.uuid4())[:6]
        
        user_data = custom_data or {
            "email": f"user_{timestamp}_{unique_id}@test.com",
            "password": f"Password_{timestamp}",
            "name": f"TestName_{unique_id}"
        }
        
        response = requests.post(
            f"{BASE_URL}/auth/register",
            json=user_data,
            timeout=10
        )
        
        if response.status_code != 200:
            pytest.fail(f"Не удалось создать пользователя: {response.status_code} - {response.text}")
        
        response_data = response.json()
        
        access_token = response_data.get("accessToken", "").replace("Bearer ", "")
        refresh_token = response_data.get("refreshToken", "")
        
        user_info = {
            **user_data,
            "accessToken": access_token,
            "refreshToken": refresh_token,
            "authHeader": {"Authorization": f"Bearer {access_token}"}
        }
        
        user_info['_created'] = True
        user_info['_timestamp'] = timestamp
        
        return user_info
    
    return _create_user


@pytest.fixture
def authenticated_user(create_user_fixture):
    return create_user_fixture()


@pytest.fixture
def auth_session(create_user_fixture):
    user_info = create_user_fixture()
    
    session = requests.Session()
    session.headers.update({
        "Authorization": f"Bearer {user_info['accessToken']}",
        "Content-Type": "application/json"
    })
    
    session.user_info = user_info
    
    yield session
    
    session.close()


@pytest.fixture
def unauth_session():
    session = requests.Session()
    session.headers.update({
        "Content-Type": "application/json"
    })
    
    yield session
    session.close()


@pytest.fixture
def get_valid_ingredients():
    try:
        response = requests.get(
            f"{BASE_URL}/ingredients",
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, dict) and "data" in data:
                ingredients = [item["_id"] for item in data["data"] if "_id" in item]
                if len(ingredients) >= 2:
                    return ingredients[:2]
    except requests.exceptions.RequestException as e:
        print(f"[INFO] Could not fetch ingredients: {e}. Using fallback IDs.")
    
    # Fallback: ID из документации
    return [
        "60d3463f7034a000269f45e7",  # Флюоресцентная булка R2-D3
        "60d3463f7034a000269f45e9"   # Мясо бессмертных моллюсков Protostomia
    ]


@pytest.fixture
def invalid_ingredient_hash():
    return [
        "invalid_hash_12345",
        "another_invalid_hash"
    ]


@pytest.fixture
def order_data_factory(get_valid_ingredients):
    def _create_order_data(ingredients=None, custom_data=None):
        if custom_data:
            return custom_data
        
        return {
            "ingredients": ingredients or get_valid_ingredients
        }
    
    return _create_order_data


@pytest.fixture
def base_url():
    return BASE_URL


@pytest.fixture
def existing_user_credentials():
    def _create_credentials():
        timestamp = int(time.time() * 1000)
        unique_id = str(uuid.uuid4())[:6]
        
        user_data = {
            "email": f"login_user_{timestamp}_{unique_id}@test.com",
            "password": f"LoginPass_{timestamp}",
            "name": f"LoginUser_{unique_id}"
        }
        
        response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
        if response.status_code != 200:
            pytest.fail(f"Не удалось создать пользователя для теста логина: {response.text}")
        
        return {
            "email": user_data["email"],
            "password": user_data["password"],
            "name": user_data["name"]
        }
    
    return _create_credentials


@pytest.fixture
def wrong_credentials():
    return {
        "email": "wrong_email@notexist.com",
        "password": "totally_wrong_password_12345"
    }


@pytest.fixture(autouse=True)
def slow_down_tests():
    yield
    time.sleep(0.3)  # 300ms задержка между тестами


# Конфигурационные хуки для pytest
def pytest_configure(config):
    print(f"\n{'='*60}")
    print("НАЧАЛО ТЕСТОВОЙ СЕССИИ")
    print(f"Базовая ссылка API: {BASE_URL}")
    print(f"Запуск с опциями: {config.option}")
    print('='*60)


def pytest_unconfigure(config):
    print(f"\n{'='*60}")
    print("ОКОНЧАНИЕ ТЕСТОВОЙ СЕССИИ")
    print('='*60)


# Хуки для улучшения отчетов Allure
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    
    if report.when == "call" and report.failed:
        # Логируем информацию о падении теста
        print(f"\n[ТЕСТ УПАЛ] {item.name}")
        if hasattr(item, 'callspec'):
            print(f"Параметры: {item.callspec.params}")