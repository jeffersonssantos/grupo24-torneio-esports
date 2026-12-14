from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from .models import Campeonato, Jogador, Partida, Time
from .serializers import (
    CampeonatoSerializer,
    JogadorSerializer,
    PartidaSerializer,
    TimeSerializer,
)


class TimeViewSet(viewsets.ModelViewSet):
    queryset = Time.objects.all()
    serializer_class = TimeSerializer


class CampeonatoViewSet(viewsets.ModelViewSet):
    queryset = Campeonato.objects.all()
    serializer_class = CampeonatoSerializer


class JogadorViewSet(viewsets.ModelViewSet):
    queryset = Jogador.objects.select_related("time")
    serializer_class = JogadorSerializer

class PartidaViewSet(viewsets.ModelViewSet):
    serializer_class = PartidaSerializer

    def get_queryset(self):
        queryset = Partida.objects.all()

        if self.action == "list":
            status = self.request.query_params.get("status")
            fase = self.request.query_params.get("fase")

            if status:
                queryset = queryset.filter(status=status)
            if fase:
                queryset = queryset.filter(fase__iexact=fase)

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
        dados["vencedor"] = partida.time_a if placar_a > placar_b else partida.time_b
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
