from django.shortcuts import render
from django.http import HttpResponse
from django.views.decorators.http import require_http_methods
import configparser
import os
from .models import Configuration

def load_grott_ini():
    """Load grott.ini configuration from the grott project directory."""
    grott_ini_path = os.path.join(os.path.dirname(__file__), '..', '..', 'grott', 'grott.ini')
    
    if not os.path.exists(grott_ini_path):
        return None
    
    config = configparser.ConfigParser()
    try:
        config.read(grott_ini_path)
        return config
    except Exception as e:
        print(f"Error reading grott.ini: {e}")
        return None

def populate_db_from_ini():
    """Populate the database with configuration from grott.ini."""
    config = load_grott_ini()
    if not config:
        return
    
    for section in config.sections():
        for key, value in config.items(section):
            # Extract description from comment lines (if available in INI)
            description = ""
            Configuration.objects.update_or_create(
                section=section,
                key=key,
                defaults={
                    'value': value,
                    'description': description
                }
            )

def index(request):
    """Display configuration table."""
    # Load fresh data from ini file on each request
    config = load_grott_ini()
    
    config_data = []
    if config:
        for section in config.sections():
            for key, value in config.items(section):
                config_data.append({
                    'section': section,
                    'key': key,
                    'value': value
                })
    
    return render(request, 'configuration/index.html', {
        'config_data': config_data
    })
