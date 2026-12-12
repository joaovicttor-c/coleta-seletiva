from django.utils import timezone
from rest_framework import serializers

from .models import Coleta, Descarte, Material, PontoColeta


class PontoColetaSerializer(serializers.ModelSerializer):
    class Meta:
        model = PontoColeta
        fields = ['id', 'nome', 'endereco', 'bairro', 'capacidade_kg']
        read_only_fields = ['id']

    def validate_capacidade_kg(self, valor):
        if valor <= 0:
            raise serializers.ValidationError('A capacidade deve ser maior que zero.')
        return valor


class MaterialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Material
        fields = ['id', 'nome', 'descricao', 'reciclavel', 'valor_por_kg']
        read_only_fields = ['id']

    def validate_valor_por_kg(self, valor):
        if valor < 0:
            raise serializers.ValidationError('O valor por kg não pode ser negativo.')
        return valor


class ColetaSerializer(serializers.ModelSerializer):
    # Lista os ids dos descartes desta coleta (vem do related_name='descartes').
    # É só para leitura: o descarte é ligado à coleta pela rota de descartes.
    descartes = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

    class Meta:
        model = Coleta
        fields = ['id', 'data_coleta', 'peso_total_kg', 'responsavel', 'status', 'descartes']
        read_only_fields = ['id', 'descartes']

    def validate_peso_total_kg(self, valor):
        if valor < 0:
            raise serializers.ValidationError('O peso total não pode ser negativo.')
        return valor


class DescarteSerializer(serializers.ModelSerializer):
    # Campos só de leitura com o nome do ponto e do material, para a resposta ficar fácil de ler.
    # "source" diz de onde vem o valor: ponto_coleta.nome = o nome do ponto ligado a este descarte.
    ponto_coleta_nome = serializers.CharField(source='ponto_coleta.nome', read_only=True)
    material_nome = serializers.CharField(source='material.nome', read_only=True)

    class Meta:
        model = Descarte
        fields = [
            'id',
            'ponto_coleta',        # recebe e devolve o id do ponto de coleta (chave estrangeira)
            'ponto_coleta_nome',
            'material',            # recebe e devolve o id do material (chave estrangeira)
            'material_nome',
            'coleta',              # id da coleta (opcional, pode ser null)
            'peso_kg',
            'data',
            'responsavel',
            'coletado',
        ]
        read_only_fields = ['id']
        # Mensagens em português para quando mandarem um id que não existe (o DRF devolve 400)
        extra_kwargs = {
            'ponto_coleta': {'error_messages': {
                'does_not_exist': 'Ponto de coleta com id {pk_value} não existe.',
                'incorrect_type': 'Envie o id (número) do ponto de coleta.',
            }},
            'material': {'error_messages': {
                'does_not_exist': 'Material com id {pk_value} não existe.',
                'incorrect_type': 'Envie o id (número) do material.',
            }},
            'coleta': {'error_messages': {
                'does_not_exist': 'Coleta com id {pk_value} não existe.',
                'incorrect_type': 'Envie o id (número) da coleta.',
            }},
        }

    def validate_peso_kg(self, valor):
        if valor <= 0:
            raise serializers.ValidationError('O peso deve ser maior que zero.')
        return valor

    def validate_data(self, valor):
        if valor > timezone.localdate():
            raise serializers.ValidationError('A data do descarte não pode ser no futuro.')
        return valor
