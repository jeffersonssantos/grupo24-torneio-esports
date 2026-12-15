from datetime import date

from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient, APITestCase

from .models import Campeonato, Jogador, Partida, Time


class CadastrosMixin:
    """Cria os times e o campeonato usados pelos testes."""

    def criar_cadastros(self):
        self.loud = Time.objects.create(
            nome="LOUD", sigla="LOUD", cidade="Sao Paulo", data_fundacao=date(2019, 3, 10)
        )
        self.furia = Time.objects.create(
            nome="FURIA", sigla="FURIA", cidade="Sao Paulo", data_fundacao=date(2017, 8, 1)
        )
        self.pain = Time.objects.create(
            nome="paiN", sigla="PAIN", cidade="Sao Paulo", data_fundacao=date(2010, 5, 20)
        )
        self.mibr = Time.objects.create(
            nome="MIBR", sigla="MIBR", cidade="Sao Paulo", data_fundacao=date(2003, 1, 15)
        )
        self.campeonato = Campeonato.objects.create(
            nome="Campeonato Brasileiro", ano=2026, formato="mata_mata", data_inicio=date(2026, 3, 1)
        )

    def criar_partida(self, time_a, time_b, **extra):
        dados = {
            "time_a": time_a,
            "time_b": time_b,
            "campeonato": self.campeonato,
            "data_hora": timezone.now(),
            "fase": "Quartas de final",
        }
        dados.update(extra)
        return Partida.objects.create(**dados)


class ResumoPartidasTest(CadastrosMixin, TestCase):

    def setUp(self):
        self.client = APIClient()
        self.url = "/api/partidas/resumo/"
        self.criar_cadastros()

    def test_resumo_sem_partidas(self):
        resposta = self.client.get(self.url)

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json(), {
            "total": 0,
            "agendadas": 0,
            "em_andamento": 0,
            "finalizadas": 0,
        })

    def test_resumo_com_partidas(self):
        self.criar_partida(self.loud, self.furia, status="agendada")
        self.criar_partida(self.pain, self.mibr, status="em_andamento", fase="Semifinal")
        self.criar_partida(
            self.loud, self.pain, status="finalizada", placar_a=2, placar_b=1, fase="Final"
        )

        resposta = self.client.get(self.url)

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json(), {
            "total": 3,
            "agendadas": 1,
            "em_andamento": 1,
            "finalizadas": 1,
        })

    def test_metodo_post_nao_permitido(self):
        resposta = self.client.post(self.url)

        self.assertEqual(resposta.status_code, 405)


class PartidaCrudTest(CadastrosMixin, APITestCase):
    """Testes do CRUD de partidas, dos filtros e da ação finalizar."""

    def setUp(self):
        self.criar_cadastros()
        self.partida = self.criar_partida(self.loud, self.furia)
        self.url_lista = "/api/partidas/"
        self.url_detalhe = f"/api/partidas/{self.partida.id}/"
        self.url_finalizar = f"/api/partidas/{self.partida.id}/finalizar/"

    def dados_validos(self, **extra):
        dados = {
            "time_a": self.pain.id,
            "time_b": self.mibr.id,
            "campeonato": self.campeonato.id,
            "data_hora": "2026-12-10T15:00:00-03:00",
            "fase": "Semifinal",
        }
        dados.update(extra)
        return dados

    # CRUD
    def test_listar_retorna_200(self):
        resposta = self.client.get(self.url_lista)
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["count"], 1)

    def test_criar_retorna_201(self):
        resposta = self.client.post(self.url_lista, self.dados_validos(), format="json")
        self.assertEqual(resposta.status_code, 201)
        self.assertEqual(resposta.json()["status"], "agendada")
        self.assertEqual(resposta.json()["time_a"], self.pain.id)
        self.assertEqual(resposta.json()["campeonato"], self.campeonato.id)
        self.assertEqual(Partida.objects.count(), 2)

    def test_detalhar_retorna_200(self):
        resposta = self.client.get(self.url_detalhe)
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["time_a"], self.loud.id)
        self.assertEqual(resposta.json()["time_b"], self.furia.id)

    def test_put_substitui_retorna_200(self):
        resposta = self.client.put(self.url_detalhe, self.dados_validos(), format="json")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["time_a"], self.pain.id)

    def test_patch_altera_parcialmente_retorna_200(self):
        resposta = self.client.patch(self.url_detalhe, {"fase": "Final"}, format="json")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["fase"], "Final")
        self.assertEqual(resposta.json()["time_a"], self.loud.id)

    def test_delete_retorna_204(self):
        resposta = self.client.delete(self.url_detalhe)
        self.assertEqual(resposta.status_code, 204)
        self.assertEqual(Partida.objects.count(), 0)

    # Erros de validação
    def test_times_iguais_retorna_400(self):
        resposta = self.client.post(
            self.url_lista, self.dados_validos(time_b=self.pain.id), format="json"
        )
        self.assertEqual(resposta.status_code, 400)

    def test_patch_deixando_times_iguais_retorna_400(self):
        resposta = self.client.patch(
            self.url_detalhe, {"time_b": self.loud.id}, format="json"
        )
        self.assertEqual(resposta.status_code, 400)

    def test_placar_negativo_retorna_400(self):
        resposta = self.client.post(
            self.url_lista, self.dados_validos(placar_a=-1), format="json"
        )
        self.assertEqual(resposta.status_code, 400)

    def test_time_inexistente_retorna_400(self):
        resposta = self.client.post(
            self.url_lista, self.dados_validos(time_a=9999), format="json"
        )
        self.assertEqual(resposta.status_code, 400)

    def test_campeonato_inexistente_retorna_400(self):
        resposta = self.client.post(
            self.url_lista, self.dados_validos(campeonato=9999), format="json"
        )
        self.assertEqual(resposta.status_code, 400)

    def test_criar_sem_campeonato_retorna_400(self):
        dados = self.dados_validos()
        del dados["campeonato"]
        resposta = self.client.post(self.url_lista, dados, format="json")
        self.assertEqual(resposta.status_code, 400)

    def test_partida_inexistente_retorna_404(self):
        resposta = self.client.get("/api/partidas/9999/")
        self.assertEqual(resposta.status_code, 404)

    def test_verbo_nao_permitido_retorna_405(self):
        resposta = self.client.put(self.url_lista, {}, format="json")
        self.assertEqual(resposta.status_code, 405)

    # Filtros
    def test_filtro_por_status(self):
        self.criar_partida(self.pain, self.mibr, status="finalizada", fase="Final")
        resposta = self.client.get("/api/partidas/?status=finalizada")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["count"], 1)
        self.assertEqual(resposta.json()["results"][0]["time_a"], self.pain.id)

    def test_filtro_por_fase(self):
        self.criar_partida(self.pain, self.mibr, fase="Final")
        resposta = self.client.get("/api/partidas/?fase=Final")
        self.assertEqual(resposta.json()["count"], 1)

    def test_filtro_por_campeonato(self):
        outro = Campeonato.objects.create(
            nome="Copa Regional", ano=2026, formato="pontos_corridos", data_inicio=date(2026, 6, 1)
        )
        self.criar_partida(self.pain, self.mibr, campeonato=outro)
        resposta = self.client.get(f"/api/partidas/?campeonato={outro.id}")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["count"], 1)
        self.assertEqual(resposta.json()["results"][0]["campeonato"], outro.id)

    def test_filtro_por_time_a(self):
        self.criar_partida(self.pain, self.mibr)
        resposta = self.client.get(f"/api/partidas/?time_a={self.pain.id}")
        self.assertEqual(resposta.json()["count"], 1)

    def test_filtro_por_time_b(self):
        self.criar_partida(self.pain, self.mibr)
        resposta = self.client.get(f"/api/partidas/?time_b={self.mibr.id}")
        self.assertEqual(resposta.json()["count"], 1)

    # Ação finalizar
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


class TimeApiTest(CadastrosMixin, APITestCase):

    def setUp(self):
        self.criar_cadastros()
        self.url_lista = "/api/times/"

    def dados_validos(self, **extra):
        dados = {
            "nome": "Fluxo",
            "sigla": "FLX",
            "cidade": "Rio de Janeiro",
            "data_fundacao": "2015-05-10",
        }
        dados.update(extra)
        return dados

    def test_listar_retorna_200(self):
        resposta = self.client.get(self.url_lista)
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["count"], 4)

    def test_criar_retorna_201(self):
        resposta = self.client.post(self.url_lista, self.dados_validos(), format="json")
        self.assertEqual(resposta.status_code, 201)
        self.assertEqual(resposta.json()["sigla"], "FLX")

    def test_detalhar_retorna_200(self):
        resposta = self.client.get(f"/api/times/{self.loud.id}/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["nome"], "LOUD")

    def test_put_retorna_200(self):
        resposta = self.client.put(
            f"/api/times/{self.loud.id}/", self.dados_validos(), format="json"
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["nome"], "Fluxo")

    def test_patch_retorna_200(self):
        resposta = self.client.patch(
            f"/api/times/{self.loud.id}/", {"cidade": "Curitiba"}, format="json"
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["cidade"], "Curitiba")

    def test_nome_repetido_retorna_400(self):
        resposta = self.client.post(
            self.url_lista, self.dados_validos(nome="LOUD"), format="json"
        )
        self.assertEqual(resposta.status_code, 400)

    def test_sigla_repetida_retorna_400(self):
        resposta = self.client.post(
            self.url_lista, self.dados_validos(sigla="LOUD"), format="json"
        )
        self.assertEqual(resposta.status_code, 400)

    def test_time_inexistente_retorna_404(self):
        resposta = self.client.get("/api/times/9999/")
        self.assertEqual(resposta.status_code, 404)

    def test_apagar_time_sem_vinculos_retorna_204(self):
        resposta = self.client.delete(f"/api/times/{self.mibr.id}/")
        self.assertEqual(resposta.status_code, 204)
        self.assertFalse(Time.objects.filter(id=self.mibr.id).exists())

    def test_apagar_time_em_partida_retorna_409(self):
        self.criar_partida(self.loud, self.furia)
        resposta = self.client.delete(f"/api/times/{self.loud.id}/")
        self.assertEqual(resposta.status_code, 409)
        self.assertTrue(Time.objects.filter(id=self.loud.id).exists())

    def test_apagar_time_com_jogador_retorna_409(self):
        Jogador.objects.create(
            nome="Gabriel", nickname="FalleN", funcao="AWPer", ativo=True, time=self.mibr
        )
        resposta = self.client.delete(f"/api/times/{self.mibr.id}/")
        self.assertEqual(resposta.status_code, 409)


class JogadorApiTest(CadastrosMixin, APITestCase):

    def setUp(self):
        self.criar_cadastros()
        self.jogador = Jogador.objects.create(
            nome="Gabriel Toledo", nickname="FalleN", funcao="AWPer", ativo=True, time=self.furia
        )
        self.url_lista = "/api/jogadores/"

    def dados_validos(self, **extra):
        dados = {
            "nome": "Bruno Lima",
            "nickname": "brLima",
            "funcao": "Entry",
            "ativo": True,
            "time": self.loud.id,
        }
        dados.update(extra)
        return dados

    def test_listar_retorna_200(self):
        resposta = self.client.get(self.url_lista)
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["count"], 1)

    def test_criar_retorna_201(self):
        resposta = self.client.post(self.url_lista, self.dados_validos(), format="json")
        self.assertEqual(resposta.status_code, 201)
        self.assertEqual(resposta.json()["time"], self.loud.id)

    def test_detalhar_retorna_200(self):
        resposta = self.client.get(f"/api/jogadores/{self.jogador.id}/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["nickname"], "FalleN")

    def test_patch_retorna_200(self):
        resposta = self.client.patch(
            f"/api/jogadores/{self.jogador.id}/", {"funcao": "IGL"}, format="json"
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["funcao"], "IGL")

    def test_nickname_repetido_retorna_400(self):
        resposta = self.client.post(
            self.url_lista, self.dados_validos(nickname="FalleN"), format="json"
        )
        self.assertEqual(resposta.status_code, 400)

    def test_time_inexistente_retorna_400(self):
        resposta = self.client.post(
            self.url_lista, self.dados_validos(time=9999), format="json"
        )
        self.assertEqual(resposta.status_code, 400)

    def test_criar_sem_time_retorna_400(self):
        dados = self.dados_validos()
        del dados["time"]
        resposta = self.client.post(self.url_lista, dados, format="json")
        self.assertEqual(resposta.status_code, 400)

    def test_jogador_inexistente_retorna_404(self):
        resposta = self.client.get("/api/jogadores/9999/")
        self.assertEqual(resposta.status_code, 404)

    def test_apagar_jogador_retorna_204(self):
        resposta = self.client.delete(f"/api/jogadores/{self.jogador.id}/")
        self.assertEqual(resposta.status_code, 204)


class CampeonatoApiTest(CadastrosMixin, APITestCase):

    def setUp(self):
        self.criar_cadastros()
        self.url_lista = "/api/campeonatos/"

    def dados_validos(self, **extra):
        dados = {
            "nome": "Copa Regional",
            "ano": 2026,
            "formato": "pontos_corridos",
            "data_inicio": "2026-06-01",
        }
        dados.update(extra)
        return dados

    def test_listar_retorna_200(self):
        resposta = self.client.get(self.url_lista)
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["count"], 1)

    def test_criar_retorna_201(self):
        resposta = self.client.post(self.url_lista, self.dados_validos(), format="json")
        self.assertEqual(resposta.status_code, 201)
        self.assertEqual(resposta.json()["formato"], "pontos_corridos")

    def test_detalhar_retorna_200(self):
        resposta = self.client.get(f"/api/campeonatos/{self.campeonato.id}/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["ano"], 2026)

    def test_formato_invalido_retorna_400(self):
        resposta = self.client.post(
            self.url_lista, self.dados_validos(formato="liga"), format="json"
        )
        self.assertEqual(resposta.status_code, 400)

    def test_campeonato_inexistente_retorna_404(self):
        resposta = self.client.get("/api/campeonatos/9999/")
        self.assertEqual(resposta.status_code, 404)

    def test_apagar_campeonato_sem_partidas_retorna_204(self):
        resposta = self.client.delete(f"/api/campeonatos/{self.campeonato.id}/")
        self.assertEqual(resposta.status_code, 204)

    def test_apagar_campeonato_com_partidas_retorna_409(self):
        self.criar_partida(self.loud, self.furia)
        resposta = self.client.delete(f"/api/campeonatos/{self.campeonato.id}/")
        self.assertEqual(resposta.status_code, 409)
        self.assertTrue(Campeonato.objects.filter(id=self.campeonato.id).exists())


class IntegridadeReferencialTest(CadastrosMixin, TestCase):
    """Testes direto nos models: PROTECT, related_name e unicidade."""

    def setUp(self):
        self.criar_cadastros()

    def test_protect_impede_apagar_time_com_partida(self):
        self.criar_partida(self.loud, self.furia)
        with self.assertRaises(ProtectedError):
            self.loud.delete()

    def test_protect_impede_apagar_campeonato_com_partida(self):
        self.criar_partida(self.loud, self.furia)
        with self.assertRaises(ProtectedError):
            self.campeonato.delete()

    def test_protect_impede_apagar_time_com_jogador(self):
        Jogador.objects.create(
            nome="Gabriel", nickname="FalleN", funcao="AWPer", ativo=True, time=self.mibr
        )
        with self.assertRaises(ProtectedError):
            self.mibr.delete()

    def test_related_names_das_duas_chaves_para_time(self):
        self.criar_partida(self.loud, self.furia)
        self.criar_partida(self.pain, self.loud)
        self.assertEqual(self.loud.partidas_como_a.count(), 1)
        self.assertEqual(self.loud.partidas_como_b.count(), 1)
        self.assertEqual(self.furia.partidas_como_b.count(), 1)

    def test_nome_do_time_e_unico(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Time.objects.create(
                    nome="LOUD", sigla="LD", cidade="Recife", data_fundacao=date(2020, 1, 1)
                )

    def test_nickname_do_jogador_e_unico(self):
        Jogador.objects.create(
            nome="Gabriel", nickname="FalleN", funcao="AWPer", ativo=True, time=self.loud
        )
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Jogador.objects.create(
                    nome="Outro", nickname="FalleN", funcao="Entry", ativo=True, time=self.furia
                )

    def test_str_dos_models(self):
        self.assertIn("LOUD", str(self.loud))
        self.assertIn("Campeonato Brasileiro", str(self.campeonato))
