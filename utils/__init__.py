# utils/__init__.py

from .logger_manager import SingletonLogger
from .custom_exceptions import SystemCommandError, SystemCommandTimeoutError
from .types import (
    CommandTypes,
    CommandResult,
    ServiceStatus,
    BatteryInfo,
    WifiNetwork,
    WifiConnectRequest,
    ConnectResult,
)
from .validators import validate_service_name

__version__ = '1.0.0'
