import requests

BASE_URL = "https://reqres.in"

def login(payload):
    url = BASE_URL + "/api/login"
    r = requests.post(url=url, json=payload, timeout=5)

    return r

def register(payload):
    url = BASE_URL + "/api/register"
    r = requests.post(url=url, json=payload, timeout=5)

    return r