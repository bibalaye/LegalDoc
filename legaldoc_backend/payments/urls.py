"""
URL configuration for the Payments app.
"""

from django.urls import path

from . import views

app_name = "payments"

urlpatterns = [
    # Stripe (EU — Card payments)
    path("create-intent/", views.create_payment_intent, name="create_payment_intent"),
    path("stripe/webhook/", views.stripe_webhook, name="stripe_webhook"),

    # PayDunya (Africa — Mobile Money: Wave, Orange Money, MTN)
    path("create-invoice/", views.create_invoice, name="create_invoice"),
    path("paydunya/callback/", views.paydunya_callback, name="paydunya_callback"),
]
