from django.db.models import ProtectedError   
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError 

from .models import Campeonato, Jogador, Partida, Time
from .serializers import (
    CampeonatoSerializer,
    JogadorSerializer,
    PartidaSerializer,
    TimeSerializer,
)



class ExclusaoProtegidaMixin:
    """Troca o erro 500 por 409 quando o registro está em uso (PROTECT)."""

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"erro": "Este registro está em uso e não pode ser removido."},
                status=status.HTTP_409_CONFLICT,
            )

def inteiro_ou_400(valor, nome):
    try:
        return int(valor)
    except ValueError:
        raise ValidationError({nome: "Informe o id como número inteiro."})

class TimeViewSet(ExclusaoProtegidaMixin, viewsets.ModelViewSet):
    queryset = Time.objects.all()
    serializer_class = TimeSerializer


class CampeonatoViewSet(ExclusaoProtegidaMixin, viewsets.ModelViewSet):
    queryset = Campeonato.objects.all()
    serializer_class = CampeonatoSerializer


class JogadorViewSet(ExclusaoProtegidaMixin, viewsets.ModelViewSet):
    queryset = Jogador.objects.select_related("time")
    serializer_class = JogadorSerializer

class PartidaViewSet(ExclusaoProtegidaMixin, viewsets.ModelViewSet):
    serializer_class = PartidaSerializer

    def get_queryset(self):
        queryset = Partida.objects.select_related("time_a", "time_b", "campeonato")

        if self.action == "list":
            params = self.request.query_params
            status_param = params.get("status")
            fase_param = params.get("fase")
            campeonato_param = params.get("campeonato")
            time_a_param = params.get("time_a")
            time_b_param = params.get("time_b")

            if status_param:
                queryset = queryset.filter(status=status_param)
            if fase_param:
                queryset = queryset.filter(fase__iexact=fase_param)
            if campeonato_param:
                queryset = queryset.filter(
                    campeonato_id=inteiro_ou_400(campeonato_param, "campeonato")
                )
            if time_a_param:
                queryset = queryset.filter(time_a_id=inteiro_ou_400(time_a_param, "time_a"))
            if time_b_param:
                queryset = queryset.filter(time_b_id=inteiro_ou_400(time_b_param, "time_b"))

        return queryset

    # Ação extra: POST /api/partidas/{id}/finalizar/
    # detail=True -> age sobre uma partida específica (por isso o {id} na URL)
    @action(detail=True, methods=["post"])
    def finalizar(self, request, pk=None):
        partida = self.get_object()  # devolve 404 sozinho se o id não existir

        if partida.status == "finalizada":
            return Response(
                {"erro": "Esta partida já foi finalizada."},
                status=status.HTTP_409_CONFLICT,
            )

        try:
            placar_a = int(request.data.get("placar_a"))
            placar_b = int(request.data.get("placar_b"))
        except (TypeError, ValueError):
            return Response(
                {"erro": "Informe placar_a e placar_b como números inteiros."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if placar_a < 0 or placar_b < 0:
            return Response(
                {"erro": "Os placares não podem ser negativos."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if placar_a == placar_b:
            return Response(
                {"erro": "Empate não é permitido. Informe um placar com vencedor."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        partida.placar_a = placar_a
        partida.placar_b = placar_b
        partida.status = "finalizada"
        partida.save()

        dados = self.get_serializer(partida).data
        dados["vencedor"] = partida.time_a.nome if placar_a > placar_b else partida.time_b.nome
        return Response(dados, status=status.HTTP_200_OK)



@api_view(["GET"])
def resumo_partidas(request):

    resumo = {
        "total": Partida.objects.count(),
        "agendadas": Partida.objects.filter(status="agendada").count(),
        "em_andamento": Partida.objects.filter(status="em_andamento").count(),
        "finalizadas": Partida.objects.filter(status="finalizada").count(),
    }

    return Response(resumo)
