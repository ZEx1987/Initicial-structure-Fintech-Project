from decimal import Decimal
from django.db import models, transaction
from django.core.exceptions import ValidationError
from wallets.models import Wallet
from banks.models import BankAccount
from ledger.models import LedgerEntry
from audit.models import AuditLog
from core.models import PixKey


class Transaction(models.Model):

    TIPO_CHOICES = [
        ("DEPOSITO", "Depósito"),
        ("TRANSFERENCIA", "Transferência"),
        ("PIX", "PIX"),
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

    pix_key = models.ForeignKey(
    PixKey,
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name="transactions"
    )

    valor = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    descricao = models.CharField(
        max_length=255,
        blank=True
    )

    idempotency_key = models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True
    )

    criada_em = models.DateTimeField(
        auto_now_add=True
    )

    wallet_destino = models.ForeignKey(
    Wallet,
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name="pix_recebidos"
    )

    class Meta:
        ordering = ["-criada_em"]

    def clean(self):
        if self.valor <= 0:
            raise ValidationError("O valor da transação deve ser maior que zero.")

        if self.idempotency_key:
            qs = Transaction.objects.filter(idempotency_key=self.idempotency_key)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError("Já existe uma transação com esta idempotency_key.")
        if self.tipo == "PIX":
            if not self.pix_key:
                raise ValidationError("Transações PIX precisam de uma chave PIX.")

            if Decimal(self.wallet.saldo) < Decimal(self.valor):
                raise ValidationError("Saldo insuficiente na wallet para esta transação PIX.")
        
        if self.tipo == "TRANSFERENCIA":
            if not self.bank_account:
                raise ValidationError("Transferências precisam de uma conta bancária.")

            if Decimal(self.wallet.saldo) < Decimal(self.valor):
                raise ValidationError("Saldo insuficiente na wallet para esta transferência.")
        if self.tipo == "PIX":
            if not self.pix_key:
                raise ValidationError("PIX precisa de uma chave PIX.")

            if Decimal(self.wallet.saldo) < Decimal(self.valor):
                raise ValidationError("Saldo insuficiente.")

            if not self.wallet_destino:
                raise ValidationError("PIX precisa de uma wallet de destino.")

            if self.wallet_destino == self.wallet:
                raise ValidationError("Não pode transferir para a mesma wallet.")    

    def save(self, *args, **kwargs):
        nova_transacao = self.pk is None

        self.full_clean()

        with transaction.atomic():
            super().save(*args, **kwargs)

            if nova_transacao:
                if self.tipo == "DEPOSITO":
                    self.wallet.saldo = Decimal(self.wallet.saldo) + Decimal(self.valor)
                    self.wallet.save()

                    LedgerEntry.objects.create(
                        wallet=self.wallet,
                        transaction=self,
                        tipo="CREDITO",
                        valor=self.valor,
                        descricao=self.descricao or "Entrada na wallet"
                    )

                elif self.tipo == "TRANSFERENCIA":
                    self.wallet.saldo = Decimal(self.wallet.saldo) - Decimal(self.valor)
                    self.wallet.save()

                    if self.bank_account:
                        self.bank_account.saldo = Decimal(self.bank_account.saldo) + Decimal(self.valor)
                        self.bank_account.save()

                    LedgerEntry.objects.create(
                        wallet=self.wallet,
                        bank_account=self.bank_account,
                        transaction=self,
                        tipo="DEBITO",
                        valor=self.valor,
                        descricao=self.descricao or "Saída da wallet para conta bancária"
                    )

                elif self.tipo == "PIX":
                    # sai da origem
                    self.wallet.saldo = Decimal(self.wallet.saldo) - Decimal(self.valor)
                    self.wallet.save()

                    # entra na destino
                    self.wallet_destino.saldo = Decimal(self.wallet_destino.saldo) + Decimal(self.valor)
                    self.wallet_destino.save()

                    # ledger débito (origem)
                    LedgerEntry.objects.create(
                        wallet=self.wallet,
                        transaction=self,
                        tipo="DEBITO",
                        valor=self.valor,
                        descricao=f"PIX enviado para {self.pix_key.chave}"
                    )

                    # ledger crédito (destino)
                    LedgerEntry.objects.create(
                        wallet=self.wallet_destino,
                        transaction=self,
                        tipo="CREDITO",
                        valor=self.valor,
                        descricao=f"PIX recebido de wallet {self.wallet.id}"
                    )   

                AuditLog.objects.create(
                    usuario=self.wallet.empresa.usuario,
                    acao=f"CRIACAO_{self.tipo}",
                    entidade="Transaction",
                    entidade_id=self.id,
                    detalhe=(
                        f"Transação {self.tipo} criada com valor {self.valor} "
                        f"na wallet {self.wallet.id} "
                        f"para empresa {self.wallet.empresa.nome}."
                    )
                )
    def __str__(self):
        return f"{self.tipo} - {self.valor}"