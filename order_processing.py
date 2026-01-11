# Константы (убрали магические числа)
DEFAULT_CURRENCY = "USD"
TAX_RATE = 0.21

COUPON_SAVE10 = "SAVE10"
COUPON_SAVE20 = "SAVE20"
COUPON_VIP = "VIP"

SAVE10_RATE = 0.10
SAVE20_HIGH_RATE = 0.20
SAVE20_LOW_RATE = 0.05
SAVE20_THRESHOLD = 200
VIP_FLAT_DISCOUNT = 50
VIP_LOW_THRESHOLD_DISCOUNT = 10
VIP_THRESHOLD = 100


def validate_request(user_id, items):
    """Валидация входных данных."""
    if user_id is None:
        raise ValueError("user_id is required")

    if items is None:
        raise ValueError("items is required")

    if not isinstance(items, list):
        raise ValueError("items must be a list")

    if len(items) == 0:
        raise ValueError("items must not be empty")

    for item in items:
        if "price" not in item or "qty" not in item:
            raise ValueError("item must have price and qty")
        if item["price"] <= 0:
            raise ValueError("price must be positive")
        if item["qty"] <= 0:
            raise ValueError("qty must be positive")


def calculate_subtotal(items):
    """Подсчет суммы товаров без скидок."""
    return sum(item["price"] * item["qty"] for item in items)


def calculate_discount(subtotal, coupon):
    """Расчет скидки на основе купона."""
    if not coupon:
        return 0

    if coupon == COUPON_SAVE10:
        return int(subtotal * SAVE10_RATE)

    if coupon == COUPON_SAVE20:
        if subtotal >= SAVE20_THRESHOLD:
            return int(subtotal * SAVE20_HIGH_RATE)
        return int(subtotal * SAVE20_LOW_RATE)

    if coupon == COUPON_VIP:
        if subtotal < VIP_THRESHOLD:
            return VIP_LOW_THRESHOLD_DISCOUNT
        return VIP_FLAT_DISCOUNT

    raise ValueError("unknown coupon")


def calculate_tax(amount):
    """Расчет налога."""
    return int(amount * TAX_RATE)


def generate_order_id(user_id, items_count):
    """Генерация ID заказа."""
    return f"{user_id}-{items_count}-X"


def process_checkout(request: dict) -> dict:
    """Главная функция обработки заказа (Отрефакторенная)."""
    user_id = request.get("user_id")
    items = request.get("items")
    coupon = request.get("coupon")
    currency = request.get("currency") or DEFAULT_CURRENCY

    # 1. Валидация
    validate_request(user_id, items)

    # 2. Расчеты
    subtotal = calculate_subtotal(items)
    discount = calculate_discount(subtotal, coupon)

    total_after_discount = max(0, subtotal - discount)
    tax = calculate_tax(total_after_discount)
    total = total_after_discount + tax

    # 3. Формирование ответа
    return {
        "order_id": generate_order_id(user_id, len(items)),
        "user_id": user_id,
        "currency": currency,
        "subtotal": subtotal,
        "discount": discount,
        "tax": tax,
        "total": total,
        "items_count": len(items),
    }