from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Partida
from .serializers import PartidaSerializer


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



@api_view(["GET"])
def resumo_partidas(request):

    resumo = {
        "total": Partida.objects.count(),
        "agendadas": Partida.objects.filter(status="agendada").count(),
        "em_andamento": Partida.objects.filter(status="em_andamento").count(),
        "finalizadas": Partida.objects.filter(status="finalizada").count(),
    }

    return Response(resumo)
