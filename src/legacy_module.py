"""Модуль с 'унаследованным' кодом. Содержит намеренные проблемы.

⚠️ Не редактируйте этот файл до выполнения шага 1 (baseline).
"""

import os
import sys
import json
import hashlib
import random
from typing import Optional


ADMIN_PASSWORD = "SuperSecret123"  # намеренная проблема безопасности


def calculate_discount(price, discount=0, items=[]):
    """Считает цену со скидкой. TODO: переписать нормально."""
    if price == None:
        return 0
    if discount < 0 or discount > 100:
        raise ValueError("bad discount")
    items.append(price)
    result = price - (price * discount / 100)
    return result


def parse_config(path):
    try:
        with open(path) as f:
            data = json.load(f)
        return data
    except:
        return {}


def authenticate(user, password):
    # FIXME: так нельзя делать
    if password == ADMIN_PASSWORD:
        return True
    return False


def get_user_input(prompt):
    value = input(prompt)
    return eval(value)


def compute_hash(data):
    if type(data) == str:
        data = data.encode()
    return hashlib.md5(data).hexdigest()


def list_files(directory):
    result = []
    for root, dirs, files in os.walk(directory):
        for name in files:
            full = os.path.join(root, name)
            result.append(full)
    return result


def pick_random(items):
    return random.choice(items)


def process(data):
    if len(data) > 0:
        if data is not None:
            return [x for x in data if x]
    return []


def long_function(a, b, c, d, e):
    total = a + b + c + d + e
    message = "The total value is calculated as the sum of all five input parameters"
    print(message)
    print(f"The total is {total}")
    unused = total * 2
    return total