from django.contrib import admin
from .models import Wallet


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ("id", "empresa", "saldo", "moeda", "ativa", "criada_em")
    list_filter = ("ativa", "moeda", "criada_em")
    search_fields = ("empresa__nome",)