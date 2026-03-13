from decimal import Decimal
from django.db import models
from django.core.exceptions import ValidationError
from wallets.models import Wallet
from banks.models import BankAccount


class Transaction(models.Model):

    

    TIPO_CHOICES = [
        ("DEPOSITO", "Depósito"),
        ("TRANSFERENCIA", "Transferência"),
    ]
    
    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.CASCADE,
        related_name="transactions"
    )

    bank_account = models.ForeignKey(
        BankAccount,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="transactions"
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

    criada_em = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['-criada_em']

    def clean(self):
        if self.valor <= 0:
            raise ValidationError("O valor da transação deve ser maior que zero.")

        if self.tipo == "TRANSFERENCIA":
            if not self.bank_account:
                raise ValidationError("Transferências precisam de uma conta bancária.")

            if Decimal(self.wallet.saldo) < Decimal(self.valor):
                raise ValidationError("Saldo insuficiente na wallet para esta transferência.")

    def save(self, *args, **kwargs):
        nova_transacao = self.pk is None

        self.full_clean()
        super().save(*args, **kwargs)

        if nova_transacao:
            if self.tipo == "DEPOSITO":
                self.wallet.saldo = Decimal(self.wallet.saldo) + Decimal(self.valor)
                self.wallet.save()

            elif self.tipo == "TRANSFERENCIA":
                self.wallet.saldo = Decimal(self.wallet.saldo) - Decimal(self.valor)
                self.wallet.save()

                if self.bank_account:
                    self.bank_account.saldo = Decimal(self.bank_account.saldo) + Decimal(self.valor)
                    self.bank_account.save()

    def __str__(self):
        return f"{self.tipo} - {self.valor}"