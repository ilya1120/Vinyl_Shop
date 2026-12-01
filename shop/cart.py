from decimal import Decimal
from uuid import uuid4

from .models import Record

MAX_QUANTITY = 99
SESSION_KEY = "vinyl_cart"
REVISION_KEY = "vinyl_cart_revision"


def quantities(request):
    return request.session.get(SESSION_KEY, {}).copy()


def save_cart(request, values):
    request.session[SESSION_KEY] = values
    request.session[REVISION_KEY] = str(uuid4())


def cart_revision(request):
    if REVISION_KEY not in request.session:
        request.session[REVISION_KEY] = str(uuid4())
    return request.session[REVISION_KEY]


def cart_badge(request):
    return {"cart_count": sum(quantities(request).values())}


def cart_rows(values, records=None):
    if records is None:
        records = Record.objects.in_bulk(int(key) for key in values)

    rows = []
    for key, quantity in values.items():
        record = records.get(int(key))
        available = record is not None and record.is_active and record.stock >= quantity
        total = record.price * quantity if record else Decimal("0")
        rows.append({
            "pk": key,
            "record": record,
            "quantity": quantity,
            "total": total,
            "available": available,
        })
    return rows
