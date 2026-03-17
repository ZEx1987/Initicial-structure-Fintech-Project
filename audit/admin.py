from django.contrib import admin
from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("id", "usuario", "acao", "entidade", "entidade_id", "criado_em")
    list_filter = ("acao", "entidade", "criado_em")
    search_fields = ("usuario__username", "entidade", "detalhe")