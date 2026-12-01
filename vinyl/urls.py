from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import include, path

from shop import views

urlpatterns = [
    path("", views.catalog, name="catalog"),
    path("records/<slug:slug>/", views.record, name="record"),
    path("register/", views.register, name="register"),
    path("login/", LoginView.as_view(template_name="shop/login.html"), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("account/", views.account, name="account"),
    path("orders/<int:pk>/", views.order_detail, name="order_detail"),
    path("cart/", views.cart_detail, name="cart"),
    path("cart/<int:pk>/add/", views.cart_add, name="cart_add"),
    path("cart/<int:pk>/update/", views.cart_update, name="cart_update"),
    path("cart/<int:pk>/remove/", views.cart_remove, name="cart_remove"),
    path("checkout/", views.checkout, name="checkout"),
    path("panel/", include("shop.panel_urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
