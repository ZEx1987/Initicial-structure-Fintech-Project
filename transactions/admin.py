from django.contrib import admin
from .models import Transaction


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("id", "wallet", "bank_account", "tipo", "valor", "descricao", "criada_em")
    list_filter = ("tipo", "criada_em", "wallet")
    search_fields = ("wallet__empresa__nome", "descricao", "bank_account__banco_nome")
    date_hierarchy = "criada_em"