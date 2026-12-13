from legacy.pricing import calculate_order_total


def test_empty_local_order_costs_zero():
    assert calculate_order_total([], "regular", None, "local") == 0


def test_zero_quantity_is_ignored():
    items = [{"price": 100, "quantity": 0}]
    assert calculate_order_total(items, "regular", None, "local") == 0


def test_negative_price_does_not_reduce_total():
    items = [{"price": 100, "quantity": 1}, {"price": -20, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 100


def test_nine_units_do_not_get_bulk_discount():
    items = [{"price": 10, "quantity": 9}]
    assert calculate_order_total(items, "regular", None, "local") == 90


def test_ten_units_get_bulk_discount():
    items = [{"price": 10, "quantity": 10}]
    assert calculate_order_total(items, "regular", None, "local") == 95


def test_regular_customer_has_no_discount_at_500():
    items = [{"price": 500, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 500


def test_staff_customer_gets_15_percent_at_1000():
    items = [{"price": 1000, "quantity": 1}]
    assert calculate_order_total(items, "staff", None, "local") == 850


def test_staff_customer_gets_20_percent_above_1000():
    items = [{"price": 1250, "quantity": 1}]
    assert calculate_order_total(items, "staff", None, "local") == 1000


def test_welcome_reduces_total_by_five_percent():
    items = [{"price": 100, "quantity": 1}]
    assert calculate_order_total(items, "regular", "WELCOME", "local") == 95


def test_spring_does_not_apply_at_300():
    items = [{"price": 300, "quantity": 1}]
    assert calculate_order_total(items, "regular", "SPRING", "local") == 300


def test_spring_deducts_50_above_300():
    items = [{"price": 400, "quantity": 1}]
    assert calculate_order_total(items, "regular", "SPRING", "local") == 350


def test_national_delivery_costs_60_at_800():
    items = [{"price": 800, "quantity": 1}]
    assert calculate_order_total(items, "guest", None, "national") == 860


def test_national_delivery_is_free_above_800():
    items = [{"price": 801, "quantity": 1}]
    assert calculate_order_total(items, "guest", None, "national") == 801


def test_international_delivery_costs_100_above_800():
    items = [{"price": 801, "quantity": 1}]
    assert calculate_order_total(items, "guest", None, "international") == 901
