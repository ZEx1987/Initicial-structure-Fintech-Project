from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class Empresa(models.Model):

    usuario = models.ForeignKey(
    User,
    on_delete=models.CASCADE,
    related_name="empresas"
    )

    nome = models.CharField(max_length=200)

    documento = models.CharField(
        max_length=20,
        unique=True
    )

    criada_em = models.DateTimeField(
        auto_now_add=True
    )

    ativa = models.BooleanField(
        default=True
    )

    def __str__(self):
        return self.nome