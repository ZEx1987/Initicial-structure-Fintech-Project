from django.db import models
from core.models import Empresa


class Wallet(models.Model):

    empresa = models.ForeignKey(
        Empresa,
        on_delete=models.CASCADE,
        related_name="wallets"
    )

    saldo = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    moeda = models.CharField(
        max_length=10,
        default="BRL"
    )

    criada_em = models.DateTimeField(
        auto_now_add=True
    )

    ativa = models.BooleanField(
        default=True
    )

    def __str__(self):
        return f"Wallet {self.id} - {self.empresa.nome}"