from typing import List

from utils import (
    SingletonLogger,
    SystemCommandError,
    SystemCommandTimeoutError,
    WifiNetwork,
    ConnectResult,
)

import subprocess
import shlex


class NetworkManagerWrapper:
    def __init__(self):
        self._log = SingletonLogger().get_logger()
        self._timeout = 5

    def _run_command(self, cmd: str) -> dict:
        self._log.info(f"Running nmcli command: {cmd}")
        try:
            result = subprocess.run(
                shlex.split(cmd),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=self._timeout
            )
            return {
                "status": result.returncode,
                "stdout": result.stdout.strip(),
                "stderr": result.stderr.strip()
            }
        except subprocess.TimeoutExpired:
            raise SystemCommandTimeoutError(command=cmd, timeout=self._timeout)
        except Exception as e:
            raise SystemCommandError(command=cmd, exception=e)

    def list_wifi_networks(self) -> List[WifiNetwork]:
        cmd = "nmcli -t -f SSID,SIGNAL,SECURITY dev wifi list"
        result = self._run_command(cmd)
        if result["status"] != 0:
            raise SystemCommandError(command=cmd, exception=result["stderr"])

        networks = []
        for line in result["stdout"].splitlines():
            parts = line.split(":")
            if len(parts) >= 3:
                ssid, signal, security = parts[:3]
                networks.append(WifiNetwork(ssid=ssid, signal=signal, security=security))
        return networks

    def connect_to_wifi(self, ssid: str, password: str = "") -> ConnectResult:
        cmd = f"nmcli dev wifi connect {shlex.quote(ssid)}"
        if password:
            cmd += f" password {shlex.quote(password)}"
        result = self._run_command(cmd)

        if result["status"] != 0:
            raise SystemCommandError(command=cmd, exception=result["stderr"])

        return ConnectResult(success=True, message=result["stdout"])

    def connect_to_hotspot(self) -> ConnectResult:
        cmd = "nmcli con up dramoun-hotspot"
        result = self._run_command(cmd)

        if result["status"] != 0:
            raise SystemCommandError(command=cmd, exception=result["stderr"])

        return ConnectResult(success=True, message=result["stdout"])
