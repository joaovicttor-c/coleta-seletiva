from django.db.models import Count, ProtectedError, Sum
from rest_framework import status, viewsets, filters
from rest_framework.decorators import action, api_view
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination

from .models import Coleta, Descarte, Material, PontoColeta
from .serializers import (
    ColetaSerializer,
    DescarteSerializer,
    MaterialSerializer,
    PontoColetaSerializer,
)

VERDADEIROS = {"true", "1", "sim"}
FALSOS = {"false", "0", "nao", "não"}


class DescartePagination(PageNumberPagination):
    page_size = 10


class ProtegidoViewSet(viewsets.ModelViewSet):
    """
    ModelViewSet que não deixa apagar um registro em uso.
    Ponto de coleta e material usam on_delete=PROTECT no Descarte.
    Se ainda existirem descartes ligados, o Django levanta ProtectedError.
    Sem este tratamento, a API devolveria erro 500. Aqui devolvemos 409 (conflito).
    """

    def destroy(self, request, *args, **kwargs):
        objeto = self.get_object()  # devolve 404 se o id não existir
        try:
            objeto.delete()
        except ProtectedError:
            quantidade = objeto.descartes.count()
            return Response(
                {"detail": f'Não é possível apagar "{objeto}": existem {quantidade} descarte(s) ligados a ele.'},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class PontoColetaViewSet(ProtegidoViewSet):
    """CRUD de pontos de coleta: /api/pontos_coleta/"""
    queryset = PontoColeta.objects.all()
    serializer_class = PontoColetaSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["nome", "bairro"]


class MaterialViewSet(ProtegidoViewSet):
    """CRUD de materiais: /api/materiais/"""
    queryset = Material.objects.all()
    serializer_class = MaterialSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["nome"]


class ColetaViewSet(viewsets.ModelViewSet):
    """
    CRUD de coletas: /api/coletas/
    Não precisa de proteção: no Descarte a coleta usa SET_NULL,
    então ao apagar a coleta os descartes continuam existindo (com coleta = null).
    """
    queryset = Coleta.objects.all()
    serializer_class = ColetaSerializer


class DescarteViewSet(viewsets.ModelViewSet):
    queryset = Descarte.objects.order_by("-data", "-id")
    serializer_class = DescarteSerializer
    pagination_class = DescartePagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    # "__nome" entra na tabela relacionada: busca pelo nome do ponto e do material
    search_fields = ["ponto_coleta__nome", "material__nome", "responsavel"]
    ordering_fields = ["data", "peso_kg", "id"]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action != "list":
            return queryset

        # Filtro pelo relacionamento: ?ponto_coleta=1
        ponto_coleta = self.request.query_params.get("ponto_coleta")
        if ponto_coleta:
            if not ponto_coleta.isdigit():
                raise ValidationError({"ponto_coleta": "Use o id (número) do ponto de coleta."})
            queryset = queryset.filter(ponto_coleta=ponto_coleta)

        # Filtro pelo relacionamento: ?material=2
        material = self.request.query_params.get("material")
        if material:
            if not material.isdigit():
                raise ValidationError({"material": "Use o id (número) do material."})
            queryset = queryset.filter(material=material)

        # Filtro pelo relacionamento: ?coleta=3
        coleta = self.request.query_params.get("coleta")
        if coleta:
            if not coleta.isdigit():
                raise ValidationError({"coleta": "Use o id (número) da coleta."})
            queryset = queryset.filter(coleta=coleta)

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
        """
        Soma do peso (kg) por material.
        Parte da tabela Material e soma os descartes ligados a cada um
        (descartes__peso_kg = o peso_kg dos descartes deste material).
        Materiais sem descarte aparecem com total 0.
        """
        materiais = Material.objects.annotate(total=Sum("descartes__peso_kg"))
        resultado = [
            {
                "material": material.id,
                "material_nome": material.nome,
                "total_kg": float(material.total or 0),
            }
            for material in materiais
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


@api_view(['GET'])
def resumo(request):
    total = Descarte.objects.count()
    peso_total = Descarte.objects.aggregate(soma=Sum('peso_kg'))['soma'] or 0

    # Consulta agregada (ponto extra): quantos descartes e quantos kg cada ponto recebeu
    por_ponto = PontoColeta.objects.annotate(
        quantidade=Count('descartes'),
        total_kg=Sum('descartes__peso_kg'),
    )
    por_ponto_coleta = [
        {
            'ponto_coleta': ponto.id,
            'nome': ponto.nome,
            'quantidade': ponto.quantidade,
            'total_kg': float(ponto.total_kg or 0),
        }
        for ponto in por_ponto
    ]

    return Response({
        'total_descartes': total,
        'peso_total_kg': peso_total,
        'por_ponto_coleta': por_ponto_coleta,
    })
