from django.db import models
from core.models import Empresa


class BankAccount(models.Model):

    empresa = models.ForeignKey(
        Empresa,
        on_delete=models.CASCADE,
        related_name="bank_accounts"
    )

    banco_nome = models.CharField(
        max_length=100
    )

    numero_conta = models.CharField(
        max_length=50
    )

    saldo = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    criada_em = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.banco_nome} - {self.empresa.nome}"