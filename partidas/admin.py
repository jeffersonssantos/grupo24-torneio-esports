from django.contrib import admin

from .models import Partida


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
    )
    list_filter = ("status", "fase")
    search_fields = ("time_a", "time_b")
