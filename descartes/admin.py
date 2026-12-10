from django.contrib import admin  # painel administrativo do Django
from .models import Descarte, PontoColeta, Material, Coleta 


@admin.register(PontoColeta)  # registra o model no admin
class PontoColetaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'bairro', 'capacidade_kg')  # identifica o ponto e mostra o dado numérico principal
    list_filter = ('bairro',)  # único campo com valores repetidos
    search_fields = ('nome', 'endereco')  # textos que alguém digitaria para achar o ponto


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ('nome', 'reciclavel', 'valor_por_kg')  # nome, se é reciclável e quanto vale
    list_filter = ('reciclavel',)  # filtro sim/não
    search_fields = ('nome',)  # busca pelo nome


@admin.register(Coleta)
class ColetaAdmin(admin.ModelAdmin):
    list_display = ('data_coleta', 'status', 'peso_total_kg', 'responsavel')  # o que importa em uma coleta
    list_filter = ('status',)  # agendada ou realizada
    search_fields = ('responsavel',)  # busca pelo responsável


@admin.register(Descarte)
class DescarteAdmin(admin.ModelAdmin):
    list_display = ('id', 'ponto_coleta', 'material', 'peso_kg', 'data', 'responsavel', 'coletado')  # como já estava
    list_filter = ('material', 'coletado', 'data')  # como já estava
    search_fields = ('ponto_coleta__nome', 'responsavel')  # ponto_coleta virou ForeignKey; __nome busca pelo nome do ponto
    ordering = ('-data', '-id')  # como já estava