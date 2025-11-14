from django.contrib import admin

from .models import Transaction


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'organization', 'appointment', 'amount', 'transaction_type', 'created_at')
    list_filter = ('organization', 'transaction_type', 'created_at')
    search_fields = ('user__username',)
