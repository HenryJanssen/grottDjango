from django.db import models
import json

# Create your models here.

class Configuration(models.Model):
    section = models.CharField(max_length=100)
    key = models.CharField(max_length=255)
    value = models.TextField()
    description = models.TextField(blank=True)
    
    class Meta:
        unique_together = ['section', 'key']
    
    def __str__(self):
        return f"{self.section}.{self.key}"


class RecordDict(models.Model):
    """Model to store record dictionary definitions from JSON files."""
    record_type = models.CharField(max_length=20, unique=True, db_index=True)
    decrypt = models.BooleanField(default=False)
    fields = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['record_type']
        verbose_name = "Record Dictionary"
        verbose_name_plural = "Record Dictionaries"
    
    def __str__(self):
        return self.record_type


class RecordField(models.Model):
    """Model to store individual fields from record definitions."""
    FIELD_TYPES = [
        ('text', 'Text'),
        ('num', 'Number'),
        ('numx', 'Number Extended'),
    ]
    
    record_dict = models.ForeignKey(RecordDict, on_delete=models.CASCADE, related_name='field_details')
    field_name = models.CharField(max_length=255, db_index=True)
    value_offset = models.IntegerField(help_text="Byte offset in the record")
    length = models.IntegerField(null=True, blank=True, help_text="Field length in bytes")
    field_type = models.CharField(max_length=10, choices=FIELD_TYPES, null=True, blank=True)
    divide = models.IntegerField(default=1, help_text="Divisor for numeric values")
    include = models.BooleanField(default=True, help_text="Include in output")
    
    class Meta:
        unique_together = ['record_dict', 'field_name']
        ordering = ['record_dict', 'value_offset']
        verbose_name_plural = "Record Fields"
    
    def __str__(self):
        return f"{self.record_dict.record_type}.{self.field_name}"
