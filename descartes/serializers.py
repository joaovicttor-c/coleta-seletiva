from django.utils import timezone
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

    def validate_peso_kg(self, valor):
        if valor <= 0:
            raise serializers.ValidationError('O peso deve ser maior que zero.')
        return valor

    def validate_data(self, valor):
        if valor > timezone.localdate():
            raise serializers.ValidationError('A data do descarte não pode ser no futuro.')
        return valor
