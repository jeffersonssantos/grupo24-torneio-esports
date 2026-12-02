from django.urls import path
from .views import resumo_partidas

urlpatterns = [
    path("resumo/", resumo_partidas, name="resumo-partidas"),
]

# As rotas do CRUD com DefaultRouter serao adicionadas pelo integrante responsavel pela API.
