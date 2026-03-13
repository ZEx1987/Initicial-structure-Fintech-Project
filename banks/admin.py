from django.contrib import admin
from .models import BankAccount


@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = ("id", "empresa", "banco_nome", "numero_conta", "saldo", "criada_em")
    list_filter = ("banco_nome", "criada_em")
    search_fields = ("empresa__nome", "banco_nome", "numero_conta")