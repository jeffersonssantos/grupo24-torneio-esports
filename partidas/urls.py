from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CampeonatoViewSet,
    JogadorViewSet,
    PartidaViewSet,
    TimeViewSet,
    resumo_partidas,
)

router = DefaultRouter()
router.register("partidas", PartidaViewSet, basename="partida")
router.register("times", TimeViewSet, basename="time")
router.register("jogadores", JogadorViewSet, basename="jogador")
router.register("campeonatos", CampeonatoViewSet, basename="campeonato")

urlpatterns = [
    # A rota resumo precisa vir antes do router, senão "resumo" é lido como <id>.
    path("partidas/resumo/", resumo_partidas, name="resumo-partidas"),
    path("", include(router.urls)),
]
