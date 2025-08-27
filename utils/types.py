from enum import Enum
from typing import List
from pydantic import BaseModel


class CommandTypes(Enum):
    STATUS = "status"
    START = "start"
    STOP = "stop"


class CommandResult(BaseModel):
    status: int
    stdout: str
    stderr: str


class ServiceStatus(CommandResult):
    ...


class BatteryInfo(BaseModel):
    status: str
    capacity_percent: int
    voltage_now_uV: int
    technology: str
    health: str


class WifiNetwork(BaseModel):
    ssid: str
    signal: str
    security: str


class WifiConnectRequest(BaseModel):
    ssid: str
    password: str = ""


class ConnectResult(BaseModel):
    success: bool
    message: str
