BASE_URL = "https://stellarburgers.education-services.ru/api"


def generate_unique_email():
    """Генерация уникального email."""
    import time
    return f"test_{int(time.time() * 1000)}@test.com"


def generate_unique_name():
    """Генерация уникального имени."""
    import time
    import uuid
    return f"Test User {int(time.time())}_{str(uuid.uuid4())[:8]}"


def generate_password():
    """Генерация пароля."""
    import time
    return f"Password_{int(time.time())}"