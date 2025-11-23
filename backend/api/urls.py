from django.urls import path
from . import views
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

urlpatterns = [
    # Auth Endpoints
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('register/', views.RegisterView.as_view(), name='register'),

    # App Endpoints
    path('upload/', views.UploadCSVView.as_view(), name='upload_csv'),
    path('history/', views.HistoryView.as_view(), name='history'),
    path('report/', views.GeneratePDFView.as_view(), name='generate_pdf'),
]