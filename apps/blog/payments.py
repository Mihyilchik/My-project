import uuid
from yookassa import Payment, Configuration
from django.conf import settings

Configuration.account_id = settings.YOOKASSA_SHOP_ID
Configuration.secret_key = settings.YOOKASSA_SECRET_KEY

def create_payment(amount, description, return_url, metadata=None):
    idempotence_key = str(uuid.uuid4())
    
    payment_data = {
        "amount": {"value": f"{amount:.2f}", "currency": "RUB"},
        "confirmation": {"type": "redirect", "return_url": return_url},
        "capture": True,
        "description": description
    }
    if metadata:
        payment_data["metadata"] = metadata
    
    try:
        payment = Payment.create(payment_data, idempotence_key)
        return payment
    except Exception as e:
        print(f"Ошибка ЮKassa: {e}")
        return None

def check_payment_status(payment_id):
    try:
        payment = Payment.find_one(payment_id)
        return payment.status
    except Exception as e:
        print(f"Ошибка проверки статуса: {e}")
        return None