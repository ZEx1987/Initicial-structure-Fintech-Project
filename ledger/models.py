from django.db import models
from wallets.models import Wallet
from banks.models import BankAccount


class LedgerEntry(models.Model):

    TIPO_CHOICES = [
        ("CREDITO", "Crédito"),
        ("DEBITO", "Débito"),
    ]

    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.CASCADE,
        related_name="ledger_entries"
    )

    bank_account = models.ForeignKey(
        BankAccount,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="ledger_entries"
    )

    transaction = models.ForeignKey(
        "transactions.Transaction",
        on_delete=models.CASCADE,
        related_name="ledger_entries"
    )

    tipo = models.CharField(
        max_length=20,
        choices=TIPO_CHOICES
    )

    valor = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    descricao = models.CharField(
        max_length=255,
        blank=True
    )

    criado_em = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["-criado_em"]

    def __str__(self):
        return f"{self.tipo} - {self.valor} - Tx {self.transaction.id}"