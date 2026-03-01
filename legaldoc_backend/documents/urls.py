"""
URL configuration for the Documents app.
"""

from django.urls import path

from . import views

app_name = "documents"

urlpatterns = [
    # Health check
    path("health/", views.HealthCheckView.as_view(), name="health_check"),

    # Document types
    path("types/", views.DocumentTypeListView.as_view(), name="document_type_list"),
    path("types/<slug:slug>/", views.DocumentTypeDetailView.as_view(), name="document_type_detail"),

    # Document requests (wizard)
    path("requests/", views.DocumentRequestCreateView.as_view(), name="document_request_create"),
    path("requests/mine/", views.UserDocumentRequestsView.as_view(), name="document_request_mine"),
    path("requests/<int:pk>/", views.DocumentRequestDetailView.as_view(), name="document_request_detail"),
    path("requests/<int:pk>/status/", views.DocumentRequestStatusView.as_view(), name="document_request_status"),

    # Generation (dev only — production uses Celery via payment webhooks)
    path("requests/<int:pk>/generate/", views.GenerateDocumentTestView.as_view(), name="document_generate_test"),

    # Download
    path("download/<uuid:token>/", views.DownloadDocumentView.as_view(), name="document_download"),
]
