from rest_framework import serializers
from .models import Campeonato, Jogador, Partida, Time


class TimeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Time
        fields = ["id", "nome", "sigla", "cidade", "data_fundacao"]
        read_only_fields = ["id"]


class CampeonatoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Campeonato
        fields = ["id", "nome", "ano", "formato", "data_inicio"]
        read_only_fields = ["id"]


class JogadorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Jogador
        fields = ["id", "nome", "nickname", "funcao", "ativo", "time"]
        read_only_fields = ["id"]
        extra_kwargs = {
            "time": {"error_messages": {"does_not_exist": "O time informado não existe."}},
        }

class PartidaSerializer(serializers.ModelSerializer):
    placar_a = serializers.IntegerField(
        min_value=0,
        required=False,
        error_messages={"min_value": "O placar do time A não pode ser negativo."},
    )
    placar_b = serializers.IntegerField(
        min_value=0,
        required=False,
        error_messages={"min_value": "O placar do time B não pode ser negativo."},
    )

    class Meta:
        model = Partida
        fields = [
            "id",
            "time_a",
            "time_b",
            "data_hora",
            "placar_a",
            "placar_b",
            "status",
            "fase",
        ]
        read_only_fields = ["id"]

    def validate(self, attrs):
        time_a = attrs.get("time_a", getattr(self.instance, "time_a", None))
        time_b = attrs.get("time_b", getattr(self.instance, "time_b", None))

        if time_a and time_b and time_a.strip().lower() == time_b.strip().lower():
            raise serializers.ValidationError(
                {"time_b": "O time A e o time B devem ser diferentes."}
            )
        return attrs

