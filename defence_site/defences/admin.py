from django.contrib import admin
from .models import Defence, DissertationCouncil, DefenceDocument

class DefenceDocumentInline(admin.TabularInline):
    model = DefenceDocument
    extra = 1

@admin.register(DissertationCouncil)
class CouncilAdmin(admin.ModelAdmin):
    list_display = ['code', 'specialty', 'chairman', 'secretary']

@admin.register(Defence)
class DefenceAdmin(admin.ModelAdmin):
    list_display = ['author', 'title', 'defence_type', 'defence_date', 'status', 'council']
    list_filter = ['defence_type', 'status', 'council']
    search_fields = ['author', 'title']
    inlines = [DefenceDocumentInline]