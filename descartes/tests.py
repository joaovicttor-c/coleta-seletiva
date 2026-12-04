from django.contrib import admin
from django.utils import timezone
from rest_framework.test import APITestCase
from .models import Descarte


class DescarteTests(APITestCase):
    def setUp(self):
        self.url = '/api/descartes/'
        self.payload = dict(ponto_coleta='Centro', material='papel', peso_kg='2.50',
                            data=str(timezone.localdate()), responsavel='Maria', coletado=False)

    def test_crud(self):
        r = self.client.post(self.url, self.payload, format='json')
        self.assertEqual(r.status_code, 201)
        detail = self.url + str(r.data['id']) + '/'
        self.assertEqual(self.client.get(detail).status_code, 200)
        self.assertEqual(self.client.put(detail, {**self.payload, 'peso_kg':'4.00'}, format='json').status_code, 200)
        self.assertEqual(self.client.patch(detail, {'coletado':True}, format='json').status_code, 200)
        self.assertEqual(self.client.delete(detail).status_code, 204)
        self.assertEqual(self.client.get(detail).status_code, 404)

    def test_validacao(self):
        for change in ({'peso_kg':0}, {'ponto_coleta':' '}, {'material':'madeira'}):
            self.assertEqual(self.client.post(self.url,{**self.payload, **change},format='json').status_code,400)

    def test_filtros_e_totais(self):
        self.client.post(self.url,self.payload,format='json')
        for query in ('?coletado=false','?material=papel','?search=Centro','?ordering=peso_kg'):
            r = self.client.get(self.url+query)
            self.assertEqual(r.status_code,200)
            self.assertEqual(len(r.data['results']),1)
        self.assertEqual(self.client.get(self.url+'?coletado=invalido').status_code,400)
        self.assertEqual(self.client.get(self.url+'total_por_material/').data[0]['total_kg'],2.5)
        self.assertEqual(self.client.get(self.url+'resumo/').data['total_descartes'],1)

    def test_coletar(self):
        r = self.client.post(self.url,self.payload,format='json')
        url = self.url+str(r.data['id'])+'/coletar/'
        self.assertEqual(self.client.post(url).status_code,200)
        self.assertEqual(self.client.post(url).status_code,409)

    def test_admin(self):
        self.assertTrue(admin.site.is_registered(Descarte))

    def test_paginacao(self):
        for i in range(11):
            self.client.post(self.url, self.payload, format='json')
        r = self.client.get(self.url+'?page=2')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['count'], 11)
        self.assertEqual(len(r.data['results']), 1)

    def test_metodo_nao_permitido(self):
        self.assertEqual(self.client.post(self.url+'resumo/').status_code, 405)
