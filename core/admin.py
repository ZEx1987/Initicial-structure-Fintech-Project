from django.contrib import admin
from .models import Empresa
from .models import Empresa, PixKey

admin.site.register(Empresa)
admin.site.register(PixKey)