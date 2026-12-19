from django.contrib import admin
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import Descarte, PontoColeta, Material, Coleta


class DescarteTests(APITestCase):
    def setUp(self):
        self.url = '/api/descartes/'
        self.ponto = PontoColeta.objects.create(
            nome='Centro', endereco='Rua A, 10', bairro='Centro', capacidade_kg='500.00')
        self.material = Material.objects.create(
            nome='Papel', descricao='Jornais e caixas', reciclavel=True, valor_por_kg='0.80')
        self.payload = dict(ponto_coleta=self.ponto.id, material=self.material.id,
                            peso_kg='2.50', data=str(timezone.localdate()),
                            responsavel='Maria', coletado=False)

    # ---------- Testes da Entrega 1 (ajustados para FKs) ----------

    def test_crud(self):
        r = self.client.post(self.url, self.payload, format='json')
        self.assertEqual(r.status_code, 201)
        detail = self.url + str(r.data['id']) + '/'
        self.assertEqual(self.client.get(detail).status_code, 200)
        self.assertEqual(self.client.put(detail, {**self.payload, 'peso_kg': '4.00'}, format='json').status_code, 200)
        self.assertEqual(self.client.patch(detail, {'coletado': True}, format='json').status_code, 200)
        self.assertEqual(self.client.delete(detail).status_code, 204)
        self.assertEqual(self.client.get(detail).status_code, 404)

    def test_validacao(self):
        for change in ({'peso_kg': 0}, {'ponto_coleta': 9999}, {'material': 9999}):
            self.assertEqual(
                self.client.post(self.url, {**self.payload, **change}, format='json').status_code, 400)

    def test_filtros_e_totais(self):
        self.client.post(self.url, self.payload, format='json')
        for query in ('?coletado=false', f'?material={self.material.id}',
                      '?search=Centro', '?ordering=peso_kg'):
            r = self.client.get(self.url + query)
            self.assertEqual(r.status_code, 200)
            self.assertEqual(len(r.data['results']), 1)
        self.assertEqual(self.client.get(self.url + '?coletado=invalido').status_code, 400)
        self.assertEqual(self.client.get(self.url + 'total_por_material/').data[0]['total_kg'], 2.5)
        self.assertEqual(self.client.get(self.url + 'resumo/').data['total_descartes'], 1)

    def test_coletar(self):
        r = self.client.post(self.url, self.payload, format='json')
        url = self.url + str(r.data['id']) + '/coletar/'
        self.assertEqual(self.client.post(url).status_code, 200)
        self.assertEqual(self.client.post(url).status_code, 409)

    def test_admin(self):
        for modelo in (Descarte, PontoColeta, Material, Coleta):
            self.assertTrue(admin.site.is_registered(modelo))

    def test_paginacao(self):
        for _ in range(11):
            self.client.post(self.url, self.payload, format='json')
        r = self.client.get(self.url + '?page=2')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['count'], 11)
        self.assertEqual(len(r.data['results']), 1)

    def test_metodo_nao_permitido(self):
        self.assertEqual(self.client.post(self.url + 'resumo/').status_code, 405)

    # ---------- Testes novos da Entrega 2 ----------

    def test_fk_inexistente(self):
        r = self.client.post(self.url, {**self.payload, 'material': 9999}, format='json')
        self.assertEqual(r.status_code, 400)

    def test_filtro_por_relacionamento(self):
        self.client.post(self.url, self.payload, format='json')
        r = self.client.get(self.url + f'?ponto_coleta={self.ponto.id}')
        self.assertEqual(r.data['count'], 1)
        self.assertEqual(self.client.get(self.url + '?material=abc').status_code, 400)

    def test_apagar_ponto_em_uso(self):
        self.client.post(self.url, self.payload, format='json')
        r = self.client.delete(f'/api/pontos_coleta/{self.ponto.id}/')
        self.assertEqual(r.status_code, 409)

    def test_apagar_material_em_uso(self):
        self.client.post(self.url, self.payload, format='json')
        r = self.client.delete(f'/api/materiais/{self.material.id}/')
        self.assertEqual(r.status_code, 409)

    def test_apagar_ponto_livre(self):
        livre = PontoColeta.objects.create(
            nome='Livre', endereco='x', bairro='y', capacidade_kg='10')
        self.assertEqual(self.client.delete(f'/api/pontos_coleta/{livre.id}/').status_code, 204)

    def test_material_duplicado(self):
        r = self.client.post('/api/materiais/',
                             {'nome': 'Papel', 'descricao': 'Outro', 'reciclavel': True,
                              'valor_por_kg': '1.00'}, format='json')
        self.assertEqual(r.status_code, 400)

    def test_apagar_coleta_mantem_descarte(self):
        coleta = Coleta.objects.create(
            data_coleta=timezone.now(), peso_total_kg='5.00', responsavel='Joao',
            status='agendada')
        r = self.client.post(self.url, {**self.payload, 'coleta': coleta.id}, format='json')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(self.client.delete(f'/api/coletas/{coleta.id}/').status_code, 204)
        self.assertIsNone(Descarte.objects.get(id=r.data['id']).coleta)
