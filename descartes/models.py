from django.db import models


class PontoColeta(models.Model):
    """Local onde as pessoas deixam o material reciclável."""

    nome = models.CharField(max_length=100)
    endereco = models.CharField(max_length=200)
    bairro = models.CharField(max_length=80)
    capacidade_kg = models.DecimalField(max_digits=8, decimal_places=2)  # quanto o ponto aguenta, em kg

    class Meta:
        ordering = ['nome']

    def __str__(self):
        return self.nome


class Material(models.Model):
    """Tipo de material reciclável (papel, plástico, vidro, metal...)."""

    nome = models.CharField(max_length=50, unique=True)             # não pode cadastrar o mesmo material duas vezes
    descricao = models.TextField()
    reciclavel = models.BooleanField()
    valor_por_kg = models.DecimalField(max_digits=6, decimal_places=2)  # dinheiro: sempre Decimal, nunca Float

    class Meta:
        ordering = ['nome']

    def __str__(self):
        return self.nome


class Coleta(models.Model):
    """Recolhimento de vários descartes de uma vez."""

    class Status(models.TextChoices):
        AGENDADA = 'agendada', 'Agendada'
        REALIZADA = 'realizada', 'Realizada'

    data_coleta = models.DateTimeField()
    peso_total_kg = models.DecimalField(max_digits=8, decimal_places=2)
    responsavel = models.CharField(max_length=100)
    status = models.CharField(max_length=10, choices=Status.choices)

    class Meta:
        ordering = ['-data_coleta']  # coletas mais recentes primeiro

    def __str__(self):
        return f'Coleta de {self.data_coleta:%d/%m/%Y %H:%M} ({self.get_status_display()})'


class Descarte(models.Model):
    # PROTECT: não deixa apagar um ponto ou material que já tem descartes (o histórico não pode sumir)
    ponto_coleta = models.ForeignKey(PontoColeta, on_delete=models.PROTECT, related_name='descartes')
    material = models.ForeignKey(Material, on_delete=models.PROTECT, related_name='descartes')
    # SET_NULL: a ligação é opcional; fica vazia até ser coletado e, se a coleta for apagada, o descarte continua existindo
    coleta = models.ForeignKey(
        Coleta, on_delete=models.SET_NULL, null=True, blank=True, related_name='descartes'
    )
    peso_kg = models.DecimalField(max_digits=8, decimal_places=2)  # número com 2 casas decimais
    data = models.DateField()                                      # data do descarte
    responsavel = models.CharField(max_length=100)                 # texto
    coletado = models.BooleanField(default=False)                  # verdadeiro ou falso

    class Meta:
        ordering = ['-data']  # mostra as datas mais recentes primeiro

    def __str__(self):
        return f'{self.material} - {self.peso_kg} kg'
