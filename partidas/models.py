from django.db import models

from django.db import models


class Partida(models.Model):
    STATUS_CHOICES = [
        ("agendada", "Agendada"),
        ("em_andamento", "Em andamento"),
        ("finalizada", "Finalizada"),
    ]
    
    time_a = models.CharField(max_length=100)
    time_b = models.CharField(max_length=100)
    data_hora = models.DateTimeField()
    placar_a = models.PositiveIntegerField(default=0)
    placar_b = models.PositiveIntegerField(default=0)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="agendada",
    )
    fase = models.CharField(max_length=100)
    
    def __str__(self):
        return f"{self.time_a} x {self.time_b}"

    class Meta:
        ordering = ["data_hora"]