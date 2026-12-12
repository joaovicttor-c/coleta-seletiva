from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import ColetaViewSet, DescarteViewSet, MaterialViewSet, PontoColetaViewSet, resumo

router = DefaultRouter()                                             # cria o router para montar as URLs a partir do viewset
router.register(r'descartes', DescarteViewSet, basename='descarte')  # liga o viewset ao prefixo "descartes" e gera as 6 rotas do CRUD
router.register(r'pontos_coleta', PontoColetaViewSet, basename='ponto-coleta')  # /api/pontos_coleta/
router.register(r'materiais', MaterialViewSet, basename='material')             # /api/materiais/
router.register(r'coletas', ColetaViewSet, basename='coleta')                   # /api/coletas/

urlpatterns = [                                                  # lista final de rotas deste app
    path('descartes/resumo/', resumo, name='descartes-resumo'),  # rota auxiliar (função); fica ANTES do router, para que "resumo" não seja lido como id e retorne 404
    path('', include(router.urls)),                              # entrega ao Django as rotas geradas pelo router
]
