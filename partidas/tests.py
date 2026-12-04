from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient
from .models import Partida


class ResumoPartidasTest(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.url = "/api/partidas/resumo/"

    # Testa o resumo sem partidas cadastradas
    def test_resumo_sem_partidas(self):
        resposta = self.client.get(self.url)

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json(), {
            "total": 0,
            "agendadas": 0,
            "em_andamento": 0,
            "finalizadas": 0,
        })

    # Testa o resumo com partidas cadastradas
    def test_resumo_com_partidas(self):
        Partida.objects.create(
            time_a="LOUD",
            time_b="FURIA",
            data_hora=timezone.now(),
            status="agendada",
            fase="Quartas de final",
        )

        Partida.objects.create(
            time_a="paiN",
            time_b="MIBR",
            data_hora=timezone.now(),
            status="em_andamento",
            fase="Semifinal",
        )

        Partida.objects.create(
            time_a="Fluxo",
            time_b="RED Canids",
            data_hora=timezone.now(),
            placar_a=2,
            placar_b=1,
            status="finalizada",
            fase="Final",
        )

        resposta = self.client.get(self.url)

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json(), {
            "total": 3,
            "agendadas": 1,
            "em_andamento": 1,
            "finalizadas": 1,
        })

    # Testa se o metodo POST nao e permitido
    def test_metodo_post_nao_permitido(self):
        resposta = self.client.post(self.url)

        self.assertEqual(resposta.status_code, 405)