# Stellar Burgers API Tests

Автоматизированные тесты API для сервиса Stellar Burgers. Проект содержит 15 тестов, проверяющих основные функции API.

## Требования

- Python 3.8+
- pip

## Быстрый старт

```bash
# 1. Установите зависимости
pip install -r requirements.txt

# 2. Запустите все тесты
python -m pytest -v

# 3. По отдельным файлам
python -m pytest tests/test_create_user.py -v
python -m pytest tests/test_login_user.py -v
python -m pytest tests/test_update_user.py -v
python -m pytest tests/test_create_order.py -v
python -m pytest tests/test_get_user_orders.py -v

# 4. Сгенерируйте отчет (опционально)
python -m pytest --html=report.html --self-contained-html
```
## Структура проекта

tests/
├── test_create_user.py        # 5 тестов создания пользователя  
├── test_login_user.py         # 2 теста авторизации  
├── test_update_user.py        # 2 теста обновления данных  
├── test_create_order.py       # 4 теста создания заказов  
└── test_get_user_orders.py    # 2 теста получения заказов  
requirements.txt               # Зависимости  
pytest.ini                    # Конфигурация  
.gitignore                    # Игнорируемые файлы  
README.md                     # Эта документация  

# Отчеты

### HTML отчет

```bash
python -m pytest --html=report.html --self-contained-html
# Отчет будет в файле report.html
```
### Allure отчет (если установлена Java)

```bash
python -m pytest --alluredir=allure-results
allure serve allure-results
```

# Зависимости

    pytest==7.4.0 - фреймворк для тестирования  

    requests==2.31.0 - HTTP запросы  

    allure-pytest==2.13.2 - генерация отчетов Allure  

    Faker==19.6.2 - генерация тестовых данных  

    pytest-html==4.1.1 - HTML отчеты  