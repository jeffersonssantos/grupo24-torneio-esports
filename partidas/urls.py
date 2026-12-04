from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import PartidaViewSet, resumo_partidas

router = DefaultRouter()
# TODO: prefixo vazio porque config/urls.py já usa "api/partidas/".
# Ao adicionar Time, Jogador e Campeonato, trocar para router.register("partidas", ...)
# e mudar o include em config/urls.py para path("api/", include("partidas.urls")).
router.register("", PartidaViewSet, basename="partida")

urlpatterns = [
    # A rota resumo precisa vir antes do router, senão "resumo" é lido como <id>.
    path("resumo/", resumo_partidas, name="resumo-partidas"),
    path("", include(router.urls)),
]

