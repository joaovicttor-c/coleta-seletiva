from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import DescarteViewSet, resumo

router = DefaultRouter()                                             # cria o router para montar as URLs a partir do viewset
router.register(r'descartes', DescarteViewSet, basename='descarte')  # liga o viewset ao prefixo "descartes" e gera as 6 rotas do CRUD

urlpatterns = [                                                  # lista final de rotas deste app
    path('descartes/resumo/', resumo, name='descartes-resumo'),  # rota auxiliar (função); fica ANTES do router, para que "resumo" não seja lido como id e retorne 404
    path('', include(router.urls)),                              # entrega ao Django as rotas geradas pelo router (/descartes/ e /descartes/<id>/)
]