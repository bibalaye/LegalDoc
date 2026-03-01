"""
URL configuration for LegalDoc AI.
"""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/documents/", include("documents.urls")),
    path("api/payments/", include("payments.urls")),
]
