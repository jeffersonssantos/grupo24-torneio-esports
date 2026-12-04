from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient, APITestCase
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


class PartidaCrudTest(APITestCase):
    """Testes do CRUD, dos filtros e da ação finalizar."""

    def setUp(self):
        self.partida = Partida.objects.create(
            time_a="LOUD",
            time_b="FURIA",
            data_hora=timezone.now(),
            fase="Quartas de final",
        )
        self.url_lista = "/api/partidas/"
        self.url_detalhe = f"/api/partidas/{self.partida.id}/"
        self.url_finalizar = f"/api/partidas/{self.partida.id}/finalizar/"

    def dados_validos(self, **extra):
        dados = {
            "time_a": "paiN",
            "time_b": "MIBR",
            "data_hora": "2026-12-10T15:00:00-03:00",
            "fase": "Semifinal",
        }
        dados.update(extra)
        return dados

    # ---------- CRUD ----------
    def test_listar_retorna_200(self):
        resposta = self.client.get(self.url_lista)
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["count"], 1)

    def test_criar_retorna_201(self):
        resposta = self.client.post(self.url_lista, self.dados_validos(), format="json")
        self.assertEqual(resposta.status_code, 201)
        self.assertEqual(resposta.json()["status"], "agendada")
        self.assertEqual(Partida.objects.count(), 2)

    def test_detalhar_retorna_200(self):
        resposta = self.client.get(self.url_detalhe)
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["time_a"], "LOUD")

    def test_put_substitui_retorna_200(self):
        resposta = self.client.put(self.url_detalhe, self.dados_validos(), format="json")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["time_a"], "paiN")

    def test_patch_altera_parcialmente_retorna_200(self):
        resposta = self.client.patch(self.url_detalhe, {"fase": "Final"}, format="json")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["fase"], "Final")
        self.assertEqual(resposta.json()["time_a"], "LOUD")

    def test_delete_retorna_204(self):
        resposta = self.client.delete(self.url_detalhe)
        self.assertEqual(resposta.status_code, 204)
        self.assertEqual(Partida.objects.count(), 0)

    # ---------- Erros ----------
    def test_times_iguais_retorna_400(self):
        resposta = self.client.post(
            self.url_lista, self.dados_validos(time_b="paiN"), format="json"
        )
        self.assertEqual(resposta.status_code, 400)

    def test_placar_negativo_retorna_400(self):
        resposta = self.client.post(
            self.url_lista, self.dados_validos(placar_a=-1), format="json"
        )
        self.assertEqual(resposta.status_code, 400)

    def test_partida_inexistente_retorna_404(self):
        resposta = self.client.get("/api/partidas/9999/")
        self.assertEqual(resposta.status_code, 404)

    def test_verbo_nao_permitido_retorna_405(self):
        resposta = self.client.put(self.url_lista, {}, format="json")
        self.assertEqual(resposta.status_code, 405)

    # ---------- Filtros ----------
    def test_filtro_por_status(self):
        Partida.objects.create(
            time_a="Fluxo", time_b="MIBR", data_hora=timezone.now(),
            status="finalizada", fase="Final",
        )
        resposta = self.client.get("/api/partidas/?status=finalizada")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["count"], 1)
        self.assertEqual(resposta.json()["results"][0]["time_a"], "Fluxo")

    def test_filtro_por_fase(self):
        Partida.objects.create(
            time_a="Fluxo", time_b="MIBR", data_hora=timezone.now(), fase="Final",
        )
        resposta = self.client.get("/api/partidas/?fase=Final")
        self.assertEqual(resposta.json()["count"], 1)

    # ---------- Ação finalizar ----------
    def test_finalizar_define_vencedor(self):
        resposta = self.client.post(
            self.url_finalizar, {"placar_a": 2, "placar_b": 1}, format="json"
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["status"], "finalizada")
        self.assertEqual(resposta.json()["vencedor"], "LOUD")
        self.partida.refresh_from_db()
        self.assertEqual(self.partida.status, "finalizada")
        self.assertEqual(self.partida.placar_a, 2)

    def test_finalizar_vencedor_time_b(self):
        resposta = self.client.post(
            self.url_finalizar, {"placar_a": 0, "placar_b": 3}, format="json"
        )
        self.assertEqual(resposta.json()["vencedor"], "FURIA")

    def test_finalizar_empate_retorna_400(self):
        resposta = self.client.post(
            self.url_finalizar, {"placar_a": 1, "placar_b": 1}, format="json"
        )
        self.assertEqual(resposta.status_code, 400)
        self.partida.refresh_from_db()
        self.assertEqual(self.partida.status, "agendada")

    def test_finalizar_sem_placares_retorna_400(self):
        resposta = self.client.post(self.url_finalizar, {}, format="json")
        self.assertEqual(resposta.status_code, 400)

    def test_finalizar_placar_negativo_retorna_400(self):
        resposta = self.client.post(
            self.url_finalizar, {"placar_a": -1, "placar_b": 2}, format="json"
        )
        self.assertEqual(resposta.status_code, 400)

    def test_finalizar_duas_vezes_retorna_409(self):
        self.client.post(self.url_finalizar, {"placar_a": 2, "placar_b": 0}, format="json")
        resposta = self.client.post(
            self.url_finalizar, {"placar_a": 3, "placar_b": 0}, format="json"
        )
        self.assertEqual(resposta.status_code, 409)

    def test_finalizar_partida_inexistente_retorna_404(self):
        resposta = self.client.post(
            "/api/partidas/9999/finalizar/", {"placar_a": 2, "placar_b": 1}, format="json"
        )
        self.assertEqual(resposta.status_code, 404)
