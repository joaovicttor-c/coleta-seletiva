from django.shortcuts import render
from django.db.models import Count, Sum
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
#from rest_framework import ValidationError
from rest_framework.response import Response

from .models import Descarte
from .serializers import DescarteSerializer

class DescarteViewSet(viewsets.ModelViewSet):   # estilo 1 do desafio: classe com o CRUD completo (os 6 verbos)
    queryset = Descarte.objects.all()           # todos os descartes
    serializer_class = DescarteSerializer       # serializer usado para ler, validar e devolver os dados

@api_view(['GET'])                                                                  # estilo 2 do desafio: função que aceita só GET (outros verbos devolvem 405)
def resumo(request):                                                                # rota auxiliar: /api/descartes/resumo/
    total = Descarte.objects.count()                                                # quantidade de descartes cadastrados
    peso_total = Descarte.objects.aggregate(soma=Sum('peso_kg'))['soma'] or 0       # soma todos os pesos ou retorna 0
    return Response({'total_descartes': total, 'peso_total_kg': peso_total})        # devolve o JSON da resposta (status 200 por padrão)