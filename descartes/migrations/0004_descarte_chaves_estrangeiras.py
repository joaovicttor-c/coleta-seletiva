import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    """Troca os campos de texto ponto_coleta e material por chaves estrangeiras
    e liga o descarte a uma coleta.

    Os campos antigos são removidos e as FKs são criadas do zero, porque um texto
    ("Centro", "papel") não pode ser convertido em um id de outra tabela.
    """

    dependencies = [
        ('descartes', '0003_coleta'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='descarte',
            name='ponto_coleta',
        ),
        migrations.RemoveField(
            model_name='descarte',
            name='material',
        ),
        migrations.AddField(
            model_name='descarte',
            name='ponto_coleta',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name='descartes',
                to='descartes.pontocoleta',
            ),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='descarte',
            name='material',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name='descartes',
                to='descartes.material',
            ),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='descarte',
            name='coleta',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='descartes',
                to='descartes.coleta',
            ),
        ),
    ]
