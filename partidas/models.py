from django.db import models


class Time(models.Model):
    nome = models.CharField(max_length=80, unique=True)
    sigla = models.CharField(max_length=5, unique=True)
    cidade = models.CharField(max_length=80)
    data_fundacao = models.DateField()

    def __str__(self):
        return self.nome

    class Meta:
        ordering = ["nome"]


class Campeonato(models.Model):
    FORMATO_CHOICES = [
        ("pontos_corridos", "Pontos corridos"),
        ("mata_mata", "Mata-mata"),
    ]

    nome = models.CharField(max_length=100)
    ano = models.PositiveIntegerField()
    formato = models.CharField(
        max_length=20,
        choices=FORMATO_CHOICES,
    )
    data_inicio = models.DateField()

    def __str__(self):
        return f"{self.nome} - {self.ano}"

    class Meta:
        ordering = ["-ano", "nome"]
        constraints = [
            models.UniqueConstraint(
                fields=["nome", "ano"],
                name="campeonato_nome_ano_unicos",
            ),
        ]


class Jogador(models.Model):
    nome = models.CharField(max_length=120)
    nickname = models.CharField(max_length=40, unique=True)
    funcao = models.CharField(max_length=30)
    ativo = models.BooleanField(default=True)
    time = models.ForeignKey(
        Time,
        on_delete=models.PROTECT,
        related_name="jogadores",
    )

    def __str__(self):
        return self.nickname

    class Meta:
        verbose_name = "Jogador"
        verbose_name_plural = "Jogadores"
        ordering = ["nickname"]


class Partida(models.Model):
    STATUS_CHOICES = [
        ("agendada", "Agendada"),
        ("em_andamento", "Em andamento"),
        ("finalizada", "Finalizada"),
    ]

    time_a = models.ForeignKey(
        Time,
        on_delete=models.PROTECT,
        related_name="partidas_como_a",
        verbose_name="Time A",
    )
    time_b = models.ForeignKey(
        Time,
        on_delete=models.PROTECT,
        related_name="partidas_como_b",
        verbose_name="Time B",
    )
    campeonato = models.ForeignKey(
        Campeonato,
        on_delete=models.PROTECT,
        related_name="partidas",
    )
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
