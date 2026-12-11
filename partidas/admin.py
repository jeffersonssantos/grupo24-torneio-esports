from django.contrib import admin

from .models import Campeonato, Jogador, Partida, Time


@admin.register(Partida)
class PartidaAdmin(admin.ModelAdmin):
    list_display = (
        "time_a",
        "time_b",
        "data_hora",
        "placar_a",
        "placar_b",
        "status",
        "fase",
        "campeonato"
    )
    list_filter = ("status", "fase", "campeonato")
    search_fields = ("time_a__nome", "time_b__nome", "campeonato__nome")


@admin.register(Time)
class TimeAdmin(admin.ModelAdmin):
    list_display = ("nome", "sigla", "cidade", "data_fundacao")
    list_filter = ("cidade",)
    search_fields = ("nome", "sigla", "cidade")


@admin.register(Campeonato)
class CampeonatoAdmin(admin.ModelAdmin):
    list_display = ("nome", "ano", "formato", "data_inicio")
    list_filter = ("ano", "formato")
    search_fields = ("nome",)


@admin.register(Jogador)
class JogadorAdmin(admin.ModelAdmin):
    list_display = ("nome", "nickname", "funcao", "ativo", "time")
    list_filter = ("ativo", "time", "funcao")
    search_fields = ("nome", "nickname", "time__nome")
