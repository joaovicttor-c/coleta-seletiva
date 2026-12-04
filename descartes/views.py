from django.shortcuts import render
from django.db.models import Count, Sum
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import Descarte
from .serializers import DescarteSerializer

VERDADEIROS = {"true", "1", "sim"}
FALSO = {"false", "0", "nao", "não"}

class DescarteViewSet(viewsets.ModelViewSet):   # estilo 1 do desafio: classe com o CRUD completo (os 6 verbos)
    queryset = Descarte.objects.all()           # todos os descartes
    serializer_class = DescarteSerializer       # serializer usado para ler, validar e devolver os dados

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action != "list": 
            return queryset
        material = self.request.query_params.get("material")
        if material: 
            validos = Descarte.Material.values
            if material.lower() not in validos: 
                raise ValidationError(
                    {"Material": f"Material inválido. use: {', '.join(validos)}."}
                )
            queryset = queryset.filter(material=material.lower())
        
        coletado = self.request.query_params.get("coletado")
        if coletado: 
            valor = coletado.strip().lower()
            if valor in VERDADEIROS: 
                queryset = queryset.filter(coletado=True)
            elif valor in FALSOS: 
                queryset = queryset.filter(coletado=False)
            else: 
                raise ValidationError({"coletado": "Valor inválido. Use true ou false"})
        return queryset

    @action(detail=False, methods=["get"], url_path="total_por_material") 
    def total_por_material(self, request):
        """Soma do peso (kg) por material."""
        somas = {
            item["material"]: item["total"]
            for item in Descarte.objects.values("material").annotate(total=Sum("peso_kg"))
        }
        resultado = [
            {
                "material": valor, 
                "material_display": rotulo, 
                "total_kg": float(somas.get(valor) or 0), 
            }    
            for valor, rotulo in Descarte.Material.choices
        ]
        return Response(resultado)
    
    @action(detail=True, methods=["post"])
    def coletar(self, request, pk=None):
        """Marca o descarte como coletado. Regra: não pode ser coletado duas vezes."""
        descarte = self.get_object()
        if descarte.coletado: 
            return Response(
                {"detail": "Este descarte já foi coletado."}, 
                status=status.HTTP_409_CONFLICT, 
            )
        descarte.coletado = True
        descarte.save(update_fields=["coletado"])
        return Response(self.get_serializer(descarte).data, status=status.HTTP_200_OK)


@api_view(['GET'])                                                                  # estilo 2 do desafio: função que aceita só GET (outros verbos devolvem 405)
def resumo(request):                                                                # rota auxiliar: /api/descartes/resumo/
    total = Descarte.objects.count()                                                # quantidade de descartes cadastrados
    peso_total = Descarte.objects.aggregate(soma=Sum('peso_kg'))['soma'] or 0       # soma todos os pesos ou retorna 0
    return Response({'total_descartes': total, 'peso_total_kg': peso_total})        # devolve o JSON da resposta (status 200 por padrão)