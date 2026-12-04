from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Partida
from .serializers import PartidaSerializer


class PartidaViewSet(viewsets.ModelViewSet):
    queryset = Partida.objects.all()
    serializer_class = PartidaSerializer


@api_view(["GET"])
def resumo_partidas(request):

    resumo = {
        "total": Partida.objects.count(),
        "agendadas": Partida.objects.filter(status="agendada").count(),
        "em_andamento": Partida.objects.filter(status="em_andamento").count(),
        "finalizadas": Partida.objects.filter(status="finalizada").count(),
    }

    return Response(resumo)
