import pytest
import requests

BASE_URL = "https://stellarburgers.education-services.ru/api"


@pytest.fixture
def api_base_url():
    return BASE_URL


@pytest.fixture
def get_valid_ingredients(api_base_url):
    try:
        response = requests.get(f"{api_base_url}/ingredients", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, dict) and "data" in data:
                ingredients = [item["_id"] for item in data["data"] if "_id" in item]
                if len(ingredients) >= 2:
                    return ingredients[:2]
    except:
        pass
    return ["60d3463f7034a000269f45e7", "60d3463f7034a000269f45e9"]


@pytest.fixture
def invalid_ingredient_hash():
    return ["invalid_hash_1", "invalid_hash_2"]