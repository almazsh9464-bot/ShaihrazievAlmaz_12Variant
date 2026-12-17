import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


# Базовый класс
class Record:
    def __init__(self, row):
        self.__transaction_id = row["transaction_id"]
        self.fields = {
            k: v for k, v in row.items()
            if k != "transaction_id"
        }

    @property
    def identifier(self):
        return self.__transaction_id

    def __getitem__(self, key):
        return self.fields[key]

    def __str__(self):
        return f"{type(self).__name__} {self.identifier}"

    def __eq__(self, other):
        if not isinstance(other, Record):
            return NotImplemented
        return self.identifier == other.identifier


# Наследование
class Transaction(Record):
    def value(self):
        return self["quantity"] * self["unit_price"]


# Поиск максимального значения
def leaders(values, choose=max):
    if not values:
        return {}

    best = choose(values.values())

    return {
        k: round(v, 2)
        for k, v in values.items()
        if v == best
    }


# Функция подсчета количества и суммы
def add(totals, key, amount=1):
    totals[key] = totals.get(key, 0) + amount


# Обработка данных
def analyze(rows):
    types = {}
    zones = {}
    stock = {}
    names = {}
    received = {}
    operators = {}
    shipped = {}

    for row in rows:
        kind = row["movement_type"]
        sku = row["product_sku"]
        operator = row["operator_name"]

        names[sku] = row["product_name"]

        # Задание 1. Количество операций
        add(types, kind)
        add(zones, row["warehouse_zone"])

        # Задание 4. Количество операций сотрудников
        add(operators, operator)

        # Задание 2. Остаток товаров
        stock.setdefault(sku, 0)

        if kind == "IN":
            add(stock, sku, row["quantity"])

            # Задание 3. Стоимость поступивших товаров
            add(received, sku, row.value())

        elif kind == "OUT":
            add(stock, sku, -row["quantity"])

            # Задание 4. Стоимость отгруженных товаров
            add(shipped, operator, row.value())

    # Поиск товара с максимальной стоимостью поступлений
    top = [
        {
            "product_sku": k,
            "product_name": names[k],
            "total": v
        }
        for k, v in leaders(received).items()
    ]

    return {
        "by_type": types,
        "by_zone": zones,
        "stock": stock,
        "top_received": top,
        "most_operations": leaders(operators),
        "top_outgoing": leaders(shipped)
    }


# Основная функция
def main():
    try:
        # Чтение JSON
        with open(ROOT / "V_12_data.json", "r",
                  encoding="utf-8-sig") as file:
            rows = [Transaction(row) for row in json.load(file)]

        # Обработка данных
        result = analyze(rows)

        # Задание 5. Запись результата
        with open(ROOT / "result.json", "w",
                  encoding="utf-8") as file:
            json.dump(result, file, ensure_ascii=False, indent=4)

        print("Программа успешно выполнена!")

    except FileNotFoundError as error:
        print("Файл не найден", error.filename)

    except json.JSONDecodeError as error:
        print("Ошибка JSON в строке", error.lineno)

    except KeyError as error:
        print("Отсутствует ключ", error)

    except (OSError, ValueError, TypeError, ZeroDivisionError) as error:
        print("Ошибка обработки", error)


if __name__ == "__main__":
    main()