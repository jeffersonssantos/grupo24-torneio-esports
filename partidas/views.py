from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(["GET"])
def resumo_partidas(request):
    from .models import Partida

    resumo = {
        "total": Partida.objects.count(),
        "agendadas": Partida.objects.filter(status="agendada").count(),
        "em_andamento": Partida.objects.filter(status="em_andamento").count(),
        "finalizadas": Partida.objects.filter(status="finalizada").count(),
    }

    return Response(resumo)
