"""
URL configuration for ExpenseManagement project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from rest_framework.authtoken import views
from ExpenseApp.views import *
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)

urlpatterns = [
    path('admin/', admin.site.urls),
    # Jwt Token End Points

    path('get-api-token/', views.obtain_auth_token,name='get-api-token'),
    path('api/token', TokenObtainPairView.as_view(), name='token_obtain_pair'),       # login
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),       # refresh access token
    path('api/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    # path("login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),


    # user resister login

    path('Expenses/register',AuthValidation.as_view({"post":"register"})),           #   will get acesstoken and refresh token
    path('Expenses/login', TokenObtainPairView.as_view(), name='token_obtain_pair'), #  with username and password will get acesstoken and refresh token


    # Expenses Endpoints

    path('Expenses/create',Expenses.as_view({"post":"create"})),
    path('Expenses/get',Expenses.as_view({"get":"list"})),
    path('Expenses/delete/<int:pk>',Expenses.as_view({"delete":"delete"})),
    path('Expenses/update/<int:pk>',Expenses.as_view({"put":"update"})),
    path('Expenses/monthsummery',Expenses.as_view({"get":"month_summery"})),

]
