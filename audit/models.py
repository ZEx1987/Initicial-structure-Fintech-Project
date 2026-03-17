from django.db import models
from django.contrib.auth.models import User


class AuditLog(models.Model):

    usuario = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs"
    )

    acao = models.CharField(
        max_length=100
    )

    entidade = models.CharField(
        max_length=100
    )

    entidade_id = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    detalhe = models.TextField(
        blank=True
    )

    criado_em = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["-criado_em"]

    def __str__(self):
        return f"{self.acao} - {self.entidade} - {self.criado_em}"