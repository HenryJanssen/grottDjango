from django.core.management.base import BaseCommand
import json
import os
from pathlib import Path
from configuration.models import RecordDict, RecordField


class Command(BaseCommand):
    help = 'Load recordDict JSON files into the database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--recorddict-path',
            type=str,
            help='Path to recorddict directory',
        )

    def handle(self, *args, **options):
        # Find recorddict directory
        recorddict_path = options.get('recorddict_path')
        
        if not recorddict_path:
            # Try to find it relative to grott directory
            grott_dir = Path(__file__).resolve().parent.parent.parent.parent.parent / 'grott'
            recorddict_path = grott_dir / 'recorddict'
        else:
            recorddict_path = Path(recorddict_path)
        
        if not recorddict_path.exists():
            self.stdout.write(
                self.style.ERROR(f'recorddict directory not found at {recorddict_path}')
            )
            return

        self.stdout.write(
            self.style.SUCCESS(f'Loading recordDict files from {recorddict_path}')
        )

        # Find all JSON files in recorddict directory
        json_files = sorted(recorddict_path.glob('*.json'))
        
        if not json_files:
            self.stdout.write(
                self.style.WARNING(f'No JSON files found in {recorddict_path}')
            )
            return

        for json_file in json_files:
            self.load_record_dict(json_file)

    def load_record_dict(self, json_file):
        """Load a single recordDict JSON file."""
        try:
            with open(json_file, 'r') as f:
                data = json.load(f)
            
            # JSON files have structure: {record_type: {field_defs...}}
            for record_type, field_defs in data.items():
                self.stdout.write(f'  Processing {record_type}...')
                
                # Extract decrypt field (boolean or string)
                decrypt_value = field_defs.get('decrypt', {})
                if isinstance(decrypt_value, dict):
                    decrypt = decrypt_value.get('value', 'False').lower() == 'true'
                else:
                    decrypt = str(decrypt_value).lower() == 'true'
                
                # Create or update RecordDict
                record_dict, created = RecordDict.objects.update_or_create(
                    record_type=record_type,
                    defaults={
                        'decrypt': decrypt,
                        'fields': field_defs,
                    }
                )
                
                if created:
                    self.stdout.write(self.style.SUCCESS(f'    Created {record_type}'))
                else:
                    self.stdout.write(f'    Updated {record_type}')
                
                # Clear existing fields
                record_dict.field_details.all().delete()
                
                # Load individual fields (skip 'decrypt' key)
                for field_name, field_def in field_defs.items():
                    if field_name == 'decrypt':
                        continue
                    
                    if not isinstance(field_def, dict):
                        continue
                    
                    value_offset = field_def.get('value')
                    # Handle non-numeric 'value' fields (e.g., 'SDM630')
                    if value_offset is not None and not isinstance(value_offset, int):
                        try:
                            value_offset = int(value_offset)
                        except (ValueError, TypeError):
                            # Skip fields with non-numeric offsets
                            continue
                    
                    pos = field_def.get('pos')  # For log-type fields
                    if pos is not None and isinstance(pos, int) and value_offset is None:
                        value_offset = pos
                    
                    length = field_def.get('length')
                    field_type = field_def.get('type')
                    divide = field_def.get('divide', 1)
                    include = field_def.get('incl', 'yes').lower() == 'yes'
                    
                    if value_offset is None:
                        continue
                    
                    RecordField.objects.create(
                        record_dict=record_dict,
                        field_name=field_name,
                        value_offset=value_offset,
                        length=length,
                        field_type=field_type,
                        divide=divide,
                        include=include,
                    )
                
                self.stdout.write(
                    self.style.SUCCESS(f'    Loaded {record_dict.field_details.count()} fields')
                )
        
        except json.JSONDecodeError as e:
            self.stdout.write(
                self.style.ERROR(f'Error parsing {json_file.name}: {e}')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error processing {json_file.name}: {e}')
            )
