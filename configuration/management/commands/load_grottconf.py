from django.core.management.base import BaseCommand
from configuration.models import Configuration
import importlib.util
import os
import json

class Command(BaseCommand):
    help = 'Load settings from grott.grottconf.Conf into Configuration model'

    def add_arguments(self, parser):
        parser.add_argument('--grott-path', type=str, help='Path to grott project (default: ../grott)')
        parser.add_argument('--vrm', type=str, default='django', help='Version string to pass to Conf')

    def handle(self, *args, **options):
        grott_path = options.get('grott_path')
        if not grott_path:
            # assume grott is sibling directory to grottDjango
            grott_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'grott'))
        else:
            grott_path = os.path.abspath(grott_path)

        conf_file = os.path.join(grott_path, 'grottconf.py')
        if not os.path.exists(conf_file):
            self.stdout.write(self.style.ERROR(f'grottconf.py not found at {conf_file}'))
            return

        # Ensure grott path is on sys.path so local imports (grottdata etc.) resolve
        import sys
        if grott_path not in sys.path:
            sys.path.insert(0, grott_path)

        # Load grottconf module from path
        spec = importlib.util.spec_from_file_location('grottconf', conf_file)
        grottconf = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(grottconf)

        # Instantiate Conf
        try:
            conf = grottconf.Conf(options.get('vrm'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error instantiating Conf: {e}'))
            return

        # Iterate over conf.parm entries
        count = 0
        for key, meta in getattr(conf, 'parm', {}).items():
            section = meta.get('type') if isinstance(meta, dict) else 'Generic'
            value = meta.get('value') if isinstance(meta, dict) else getattr(conf, key, None)
            environ = meta.get('environ') if isinstance(meta, dict) else None
            show = meta.get('show') if isinstance(meta, dict) else True

            # Ensure serializable storage
            try:
                stored_value = json.dumps(value)
            except Exception:
                # fallback to string
                stored_value = str(value)

            description = ''
            if environ:
                description = f'environ={environ} show={show}'
            else:
                description = f'show={show}'

            # Create or update Configuration
            Configuration.objects.update_or_create(
                section=section,
                key=key,
                defaults={'value': stored_value, 'description': description}
            )
            count += 1

        self.stdout.write(self.style.SUCCESS(f'Loaded {count} configuration entries from grottconf.'))
