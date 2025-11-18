from django.http import JsonResponse, HttpResponse
from django.core.serializers.json import DjangoJSONEncoder
from django.db.models import Model, QuerySet
from django.db.models.fields.files import FieldFile
from datetime import datetime, date
import inspect
from decimal import Decimal

class CustomJSONEncoder(DjangoJSONEncoder):
    def default(self, obj):
        # Handle Django Models
        if isinstance(obj, Model):
            return self.model_to_dict(obj)
        # Handle QuerySets
        if isinstance(obj, QuerySet):
            return list(obj.values())
        # Handle DateTime
        if isinstance(obj, (datetime, date)):
            return obj.isoformat()
        # Handle Decimal
        if isinstance(obj, Decimal):
            return str(obj)
        # Handle File Fields
        if isinstance(obj, FieldFile):
            return str(obj) if obj else None
        try:
            return super().default(obj)
        except TypeError:
            return str(obj)

    @staticmethod
    def model_to_dict(instance):
        try:
            data = {}
            for field in instance._meta.fields:
                field_name = field.name
                try:
                    value = getattr(instance, field_name)

                    # Handle foreign key relationships
                    if isinstance(value, Model):
                        value = {
                            'id': value.id,
                            'str': str(value),
                        }
                    # Handle other field types
                    elif isinstance(value, (datetime, date)):
                        value = value.isoformat()
                    elif isinstance(value, Decimal):
                        value = str(value)
                    elif isinstance(value, FieldFile):
                        value = str(value) if value else None

                    data[field_name] = value
                except Exception as e:
                    data[field_name] = f"Error getting field: {str(e)}"
            return data
        except Exception as e:
            return f"Error converting model to dict: {str(e)}"

def dd(*args):
    """
    Simple debug function that returns any type of data as JSON response
    """
    try:
        # If single argument, return it directly
        if len(args) == 1:
            return JsonResponse(
                args[0],
                encoder=CustomJSONEncoder,
                safe=False,
                json_dumps_params={'indent': 2}
            )

        # If multiple arguments, return as array
        return JsonResponse(
            args,
            encoder=CustomJSONEncoder,
            safe=False,
            json_dumps_params={'indent': 2}
        )
    except Exception as e:
        # Return error message if something goes wrong
        return JsonResponse({
            'error': f'Debug error: {str(e)}',
            'type': 'debug_error'
        }, status=500)
