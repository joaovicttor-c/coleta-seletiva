
from django.contrib import admin
from .models import Descarte


@admin.register(Descarte)
class DescarteAdmin(admin.ModelAdmin):
    list_display = ('id', 'ponto_coleta', 'material', 'peso_kg', 'data', 'responsavel', 'coletado')
    list_filter = ('material', 'coletado', 'data')
    search_fields = ('ponto_coleta', 'responsavel')
    ordering = ('-data', '-id')
