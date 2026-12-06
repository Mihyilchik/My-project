import uuid
from yookassa import Payment, Configuration
from django.conf import settings
from django.urls import reverse


Configuration.account_id = settings.YOOKASSA_SHOP_ID
Configuration.secret_key = settings.YOOKASSA_SECRET_KEY

def create_payment(request, amount, description="Оплата заказа"):
    """
    Создает платеж и возвращает URL для перенаправления.
    """
    idempotence_key = str(uuid.uuid4())
    # Куда вернется пользователь после оплаты
    return_url = request.build_absolute_uri(reverse('blog:payment_success'))

    payment_data = {
        "amount": {
            "value": f"{amount:.2f}",
            "currency": "RUB"
        },
        "confirmation": {
            "type": "redirect",
            "return_url": return_url
        },
        "capture": True,
        "description": description
    }

    try:
        payment = Payment.create(payment_data, idempotence_key)
        return payment.confirmation.confirmation_url
    except Exception as e:
        print(f"Ошибка ЮKassa: {e}")
        return None