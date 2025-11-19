from django.contrib import admin
from .models import Configuration, RecordDict, RecordField

# Register your models here.

@admin.register(Configuration)
class ConfigurationAdmin(admin.ModelAdmin):
    list_display = ['section', 'key', 'value']
    list_filter = ['section']
    search_fields = ['section', 'key', 'value']
    readonly_fields = ['section', 'key']


class RecordFieldInline(admin.TabularInline):
    model = RecordField
    extra = 0
    fields = ['field_name', 'value_offset', 'length', 'field_type', 'divide', 'include']
    readonly_fields = ['field_name', 'value_offset', 'length', 'field_type', 'divide', 'include']


@admin.register(RecordDict)
class RecordDictAdmin(admin.ModelAdmin):
    list_display = ['record_type', 'decrypt', 'field_count', 'created_at']
    list_filter = ['decrypt', 'created_at']
    search_fields = ['record_type']
    readonly_fields = ['record_type', 'decrypt', 'created_at', 'updated_at']
    inlines = [RecordFieldInline]
    
    def field_count(self, obj):
        return obj.field_details.count()
    field_count.short_description = "Field Count"


@admin.register(RecordField)
class RecordFieldAdmin(admin.ModelAdmin):
    list_display = ['field_name', 'record_dict', 'value_offset', 'length', 'field_type', 'divide', 'include']
    list_filter = ['record_dict', 'field_type', 'include']
    search_fields = ['field_name', 'record_dict__record_type']
    readonly_fields = ['record_dict', 'field_name']
