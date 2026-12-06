"""
URL configuration for config project.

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
from payments.views import checkout, receipt, request_refund, refund_queue, refund_detail, reject_refund, approve_refund, home

urlpatterns = [
    path('admin/', admin.site.urls),
    path("checkout/", checkout, name="checkout"),
    path("payments/<int:payment_id>/receipt/", receipt, name="receipt"),
    path("payments/<int:payment_id>/refund/", request_refund, name="request_refund"),
    path("refunds/", refund_queue, name="refund_queue"),
    path("refunds/<int:claim_id>/", refund_detail, name="refund_detail"),
    path("refunds/<int:claim_id>/reject/", reject_refund, name="reject_refund"),
    path("refunds/<int:claim_id>/approve/", approve_refund, name="approve_refund"),
    path("", home, name="home"),
]
