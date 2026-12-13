"""Розрахунок вартості замовлення."""

BULK_MIN_QUANTITY = 10
BULK_DISCOUNT = 0.05

STANDARD_DISCOUNT_THRESHOLD = 500
HIGH_DISCOUNT_THRESHOLD = 1000
CUSTOMER_DISCOUNTS = {
    "regular": (0.05, 0.10),
    "vip": (0.10, 0.15),
    "staff": (0.15, 0.20),
}

WELCOME_DISCOUNT = 0.05
SPRING_DISCOUNT_THRESHOLD = 300
SPRING_DISCOUNT = 50

DELIVERY_THRESHOLD = 800
NATIONAL_DELIVERY = 60
INTERNATIONAL_DELIVERY = 150
DISCOUNTED_INTERNATIONAL_DELIVERY = 100


def _subtotal(items):
    total = 0
    for item in items:
        quantity = item["quantity"]
        if not (quantity > 0 and item["price"] > 0):
            continue

        line = item["price"] * quantity
        if quantity >= BULK_MIN_QUANTITY:
            line = line - line * BULK_DISCOUNT
        total = total + line
    return total


def _apply_customer_discount(total, customer_type):
    for eligible_type, (standard_rate, high_rate) in CUSTOMER_DISCOUNTS.items():
        if customer_type != eligible_type:
            continue
        if total > HIGH_DISCOUNT_THRESHOLD:
            return total - total * high_rate
        if total > STANDARD_DISCOUNT_THRESHOLD:
            return total - total * standard_rate
        break
    return total


def _apply_promo(total, promo_code):
    if promo_code == "WELCOME":
        total = total - total * WELCOME_DISCOUNT
    if promo_code == "SPRING" and total > SPRING_DISCOUNT_THRESHOLD:
        total = total - SPRING_DISCOUNT
    return total


def _delivery_fee(total, region):
    if region == "local":
        return 0
    if region == "national":
        return 0 if total > DELIVERY_THRESHOLD else NATIONAL_DELIVERY
    return (
        DISCOUNTED_INTERNATIONAL_DELIVERY if total > DELIVERY_THRESHOLD else INTERNATIONAL_DELIVERY
    )


def calculate_order_total(items, customer_type, promo_code, region):
    total = _subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo(total, promo_code)
    total = total + _delivery_fee(total, region)
    if total < 0:
        total = 0
    return round(total, 2)
