from django.contrib import admin
from .models import LedgerEntry


@admin.register(LedgerEntry)
class LedgerEntryAdmin(admin.ModelAdmin):
    list_display = ("id", "transaction", "wallet", "bank_account", "tipo", "valor", "criado_em")
    list_filter = ("tipo", "criado_em")
    search_fields = ("descricao", "wallet__empresa__nome")