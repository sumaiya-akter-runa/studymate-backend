from django.contrib import admin
from django.contrib.auth import get_user_model

User = get_user_model()

_wanted = ("id", "email", "first_name", "last_login", "date_joined", "is_active", "is_staff")
_fields = [f.name for f in User._meta.fields if f.name in _wanted]


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = _fields
    search_fields = ("email", "first_name")
    ordering = ("-id",)
