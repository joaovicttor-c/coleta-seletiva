from django.db import models


class Descarte(models.Model):
    MATERIAIS = [
        ('papel', 'Papel'),
        ('plastico', 'Plástico'),
        ('vidro', 'Vidro'),
        ('metal', 'Metal'),
    ]

    ponto_coleta = models.CharField(max_length=100)               # texto
    material = models.CharField(max_length=10, choices=MATERIAIS)  # texto com opções
    peso_kg = models.DecimalField(max_digits=8, decimal_places=2)  # número com 2 casas decimais
    data = models.DateField()                                      # data do descarte
    responsavel = models.CharField(max_length=100)                 # texto
    coletado = models.BooleanField(default=False)                  # verdadeiro ou falso

    class Meta:
        ordering = ['-data']  # mostra as datas mais recentes primeiro

    def __str__(self):
        return f'{self.material} - {self.peso_kg} kg'
