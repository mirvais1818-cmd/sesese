import os
import sys
import math
import json
import random

# Глобальные переменные (проблема 7: нулевая тестируемость)
ORDERS_DB = []
TOTAL_REVENUE = 0

def add_order_to_history(order, history=[]):  # Проблема 5: изменяемый аргумент по умолчанию
    history.append(order)
    return history

def save_to_file(data):
    # Проблема 5: отсутствие контекстного менеджера (with) и голый except
    try:
        f = open("orders_v1.txt", "a")
        f.write(str(data) + "\n")
        f.close()
    except:
        print("Error saving file")

def calculate_and_process_order(order_type, weight, distance, is_vip, promo_code, customer_name, city, address):
    # Проблема 1: God-функция (всё в одном месте: валидация, расчёт, сохранение, вывод)
    # Проблема 6: нет type hints, старое форматирование строк (% и .format)
    global TOTAL_REVENUE
    global ORDERS_DB

    print("Processing order for %s..." % customer_name)

    if weight <= 0:
        print("Invalid weight!")
        return None
    if distance <= 0:
        print("Invalid distance!")
        return None

    cost = 0

    # Проблема 2: сложные ветвления (if / elif / else на 5+ веток)
    # Проблема 3: магические числа и строки
    if order_type == "standard":
        base = 300
        cost = base + weight * 120 + distance * 15
        if weight > 20:
            cost = cost + 500
    elif order_type == "express":
        base = 700
        cost = base + weight * 200 + distance * 30
        if weight > 20:
            cost = cost + 800
    elif order_type == "overnight":
        base = 1200
        cost = base + weight * 300 + distance * 50
        if weight > 15:
            cost = cost + 1500
    elif order_type == "fragile":
        base = 500
        cost = base + weight * 180 + distance * 25
        cost = cost * 1.25
    elif order_type == "cold":
        base = 900
        cost = base + weight * 250 + distance * 40
        if distance > 100:
            cost = cost + 1000
    else:
        print("Unknown order type: {}".format(order_type))
        return None

    # Проблема 4: дублирование кода (повторяющиеся блоки расчёта скидок и налогов)
    if is_vip == True:
        discount = cost * 0.15
        cost = cost - discount
        print("VIP discount applied: %.2f" % discount)

    if promo_code == "SALE10":
        discount = cost * 0.10
        cost = cost - discount
        print("Promo discount applied: %.2f" % discount)
    elif promo_code == "WELCOME":
        discount = cost * 0.05
        cost = cost - discount
        print("Promo discount applied: %.2f" % discount)

    # Дублирование расчёта НДС и округления
    tax = cost * 0.12
    final_cost = round(cost + tax, 2)

    if final_cost < 0:
        final_cost = 0

    order_record = {
        "customer": customer_name,
        "city": city,
        "address": address,
        "type": order_type,
        "weight": weight,
        "distance": distance,
        "cost": final_cost
    }

    ORDERS_DB.append(order_record)
    add_order_to_history(order_record)
    TOTAL_REVENUE = TOTAL_REVENUE + final_cost
    save_to_file(order_record)

    print("Order complete! Total cost: %.2f KZT" % final_cost)
    return final_cost

def calculate_bulk_orders(orders):
    # Дублирование логики расчёта
    results = []
    for o in orders:
        t = o["type"]
        w = o["weight"]
        d = o["distance"]
        c = 0
        if t == "standard":
            c = 300 + w * 120 + d * 15
        elif t == "express":
            c = 700 + w * 200 + d * 30
        elif t == "overnight":
            c = 1200 + w * 300 + d * 50
        elif t == "fragile":
            c = (500 + w * 180 + d * 25) * 1.25
        elif t == "cold":
            c = 900 + w * 250 + d * 40
        tax = c * 0.12
        results.append(round(c + tax, 2))
    return results

if __name__ == "__main__":
    print("=== Legacy Delivery System v1 ===")
    name = input("Customer name: ")
    c = input("City: ")
    addr = input("Address: ")
    t = input("Type (standard/express/overnight/fragile/cold): ")
    w = float(input("Weight (kg): "))
    d = float(input("Distance (km): "))
    calculate_and_process_order(t, w, d, True, "SALE10", name, c, addr)
