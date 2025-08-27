from pathlib import Path
import platform

from utils import SingletonLogger, SystemCommandError, BatteryInfo

BATTERY_PATH = Path("/sys/class/power_supply/BAT0")


class BatteryStatusWrapper:
    def __init__(self):
        self._log = SingletonLogger().get_logger()

        # Only check for battery path on non-Windows systems
        if platform.system() != "Windows":
            if not BATTERY_PATH.exists():
                raise SystemCommandError(command="battery", exception=Exception("Battery path not found"))

    @staticmethod
    def _read_file(filename: str) -> str:
        file_path = BATTERY_PATH / filename

        try:
            with open(file_path, "r") as f:
                return f.read().strip()
        except Exception as e:
            raise SystemCommandError(command=f"read {file_path}", exception=e)

    def get_battery_info(self) -> BatteryInfo:
        info = BatteryInfo(
            status=self._read_file("status"),
            capacity_percent=int(self._read_file("capacity")),
            voltage_now_uV=int(self._read_file("voltage_now")),
            technology=self._read_file("technology"),
            health=self._read_file("health") if (BATTERY_PATH / "health").exists() else "Unknown"
        )
        self._log.info("Battery info fetch successful.")
        return info
