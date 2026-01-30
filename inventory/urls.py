from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PlantViewSet, TransaksiViewSet

router = DefaultRouter()
router.register(r'plants', PlantViewSet)
router.register(r'transaksi', TransaksiViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
