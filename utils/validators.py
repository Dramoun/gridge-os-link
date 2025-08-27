import re
from functools import wraps


def validate_service_name(func):
    @wraps(func)
    def wrapper(self, service_name, *args, **kwargs):
        if not re.match(r"^[\w@.\-]+$", service_name):
            raise ValueError(f"Invalid service name: {service_name}")
        return func(self, service_name, *args, **kwargs)
    return wrapper
