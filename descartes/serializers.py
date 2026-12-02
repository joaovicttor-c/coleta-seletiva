from rest_framework import serializers

from .models import Descarte


class DescarteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Descarte
        fields = [
            'id',
            'ponto_coleta',
            'material',
            'peso_kg',
            'data',
            'responsavel',
            'coletado',
        ]
        read_only_fields = ['id']
