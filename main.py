from typing import List

from fastapi import FastAPI, HTTPException, Request, APIRouter
from fastapi.staticfiles import StaticFiles
from fastapi.openapi.docs import get_swagger_ui_html

from network import NetworkManagerWrapper
from services import SystemCtlWrapper
from battery import BatteryStatusWrapper

from utils import (
    SystemCommandError,
    SystemCommandTimeoutError,
    ServiceStatus,
    BatteryInfo,
    WifiNetwork,
    WifiConnectRequest,
    ConnectResult,
)

app = FastAPI(docs_url=None, redoc_url=None)
api = APIRouter(prefix="/api/py")

app.mount("/static", StaticFiles(directory="static"), name="static")

systemctl = SystemCtlWrapper()
battery = BatteryStatusWrapper()
nm = NetworkManagerWrapper()


@api.get("/docs", include_in_schema=False)
async def custom_swagger_ui_html():
    return get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title="Gridge-os-link API swagger",
        swagger_js_url="/static/swagger-ui-bundle.js",
        swagger_css_url="/static/swagger-ui.css",
        swagger_favicon_url="/static/favicon.ico"
    )


@app.middleware("http")
async def restrict_remote_requests(request: Request, call_next):
    client_host = request.client.host

    if not (
        client_host.startswith("127.") or
        client_host.startswith("192.168.") or
        client_host.startswith("10.") or
        client_host == "::1"
    ):
        raise HTTPException(status_code=403, detail="Access forbidden: local network only")

    response = await call_next(request)
    return response


@api.get("/service/{service_name}/status", response_model=ServiceStatus)
def get_service_status(service_name: str):
    try:
        return systemctl.get_service_status(service_name)
    except (SystemCommandError, SystemCommandTimeoutError) as e:
        raise HTTPException(status_code=500, detail=str(e))


@api.post("/service/{service_name}/start", response_model=ServiceStatus)
def start_service(service_name: str):
    try:
        return systemctl.start_service(service_name)
    except (SystemCommandError, SystemCommandTimeoutError) as e:
        raise HTTPException(status_code=500, detail=str(e))


@api.post("/service/{service_name}/stop", response_model=ServiceStatus)
def stop_service(service_name: str):
    try:
        return systemctl.stop_service(service_name)
    except (SystemCommandError, SystemCommandTimeoutError) as e:
        raise HTTPException(status_code=500, detail=str(e))


@api.get("/battery/status", response_model=BatteryInfo)
def get_battery_status():
    try:
        return battery.get_battery_info()
    except SystemCommandError as e:
        raise HTTPException(status_code=500, detail=str(e))


@api.get("/wifi/list", response_model=List[WifiNetwork])
def list_wifi():
    try:
        return nm.list_wifi_networks()
    except (SystemCommandError, SystemCommandTimeoutError) as e:
        raise HTTPException(status_code=500, detail=str(e))


@api.post("/wifi/connect", response_model=ConnectResult)
def connect_wifi(req: WifiConnectRequest):
    try:
        return nm.connect_to_wifi(req.ssid, req.password)
    except (SystemCommandError, SystemCommandTimeoutError) as e:
        raise HTTPException(status_code=500, detail=str(e))


@api.get("/wifi/hotspot-connect", response_model=ConnectResult)
def wifi_status():
    try:
        return nm.connect_to_hotspot()
    except (SystemCommandError, SystemCommandTimeoutError) as e:
        raise HTTPException(status_code=500, detail=str(e))


app.include_router(api)
