from datetime import datetime
from decimal import Decimal

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.core.validators import RegexValidator

from .cart import MAX_QUANTITY
from .models import Genre, Order, Record

User = get_user_model()


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(label="Электронная почта")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")


class ProfileForm(forms.ModelForm):
    email = forms.EmailField(label="Электронная почта")

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")


class QuantityForm(forms.Form):
    quantity = forms.IntegerField(min_value=1, max_value=MAX_QUANTITY)


class CheckoutForm(forms.Form):
    quote = forms.CharField(widget=forms.HiddenInput)
    recipient = forms.CharField(label="Имя получателя", max_length=120)
    email = forms.EmailField(label="Электронная почта")
    phone = forms.CharField(
        label="Телефон",
        max_length=30,
        validators=[RegexValidator(
            r"^\+?[0-9][0-9\s()\-]{5,28}[0-9]$",
            "Введите номер телефона, например +7 900 123-45-67.",
        )],
    )
    delivery = forms.ChoiceField(
        label="Способ получения",
        choices=[(Order.Delivery.PICKUP, "Самовывоз · бесплатно"),
                 (Order.Delivery.COURIER, f"Курьер · {Order.DELIVERY_PRICE:.0f} ₽")],
    )
    address = forms.CharField(
        label="Адрес доставки", required=False, max_length=240,
        help_text="Укажите город, улицу, дом и квартиру при доставке курьером.",
    )
    comment = forms.CharField(
        label="Комментарий", required=False, max_length=500, widget=forms.Textarea(attrs={"rows": 3})
    )

    def clean(self):
        data = super().clean()
        if data.get("delivery") == Order.Delivery.COURIER and not data.get("address"):
            self.add_error("address", "Укажите адрес доставки.")
        return data


class RecordForm(forms.ModelForm):
    revision = forms.CharField(required=False, widget=forms.HiddenInput)
    price = forms.DecimalField(label="Цена, ₽", min_value=Decimal("0.01"), max_digits=9, decimal_places=2)
    cover = forms.ImageField(
        label="Обложка", required=False,
        help_text="JPEG, PNG или WebP, до 5 МБ и до 4000 × 4000 пикселей.",
    )

    class Meta:
        model = Record
        fields = (
            "title", "artist", "slug", "genre", "year", "format", "label",
            "description", "price", "stock", "cover", "is_active",
        )
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}
        help_texts = {"slug": "Например midnight-drive. Используйте латиницу, цифры и дефисы."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial["revision"] = self.instance.updated_at.isoformat()

    def clean_cover(self):
        image = self.cleaned_data["cover"]
        if not image or image == self.initial.get("cover"):
            return image
        if image.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Размер изображения превышает 5 МБ.")
        if image.image.format not in {"JPEG", "PNG", "WEBP"}:
            raise forms.ValidationError("Загрузите изображение JPEG, PNG или WebP.")
        if max(image.image.size) > 4000:
            raise forms.ValidationError("Размер обложки не должен превышать 4000 × 4000 пикселей.")
        extension = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}[image.image.format]
        image.name = f"cover.{extension}"
        return image

    def clean_revision(self):
        revision = self.cleaned_data["revision"]
        if self.instance.pk:
            try:
                matches = datetime.fromisoformat(revision) == self.instance.updated_at
            except ValueError:
                matches = False
            if not matches:
                raise forms.ValidationError("Пластинка была обновлена. Откройте форму заново.")
        return revision


class GenreForm(forms.ModelForm):
    class Meta:
        model = Genre
        fields = ("name", "slug")
        help_texts = {"slug": "Например jazz. Используйте латиницу, цифры и дефисы."}


class OrderStatusForm(forms.Form):
    status = forms.ChoiceField(label="Новый статус")

    def __init__(self, *args, order, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["status"].choices = [
            (status.value, status.label) for status in order.available_statuses()
        ]
