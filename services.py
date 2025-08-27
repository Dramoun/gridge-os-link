import subprocess
import shlex

from utils import (
    SingletonLogger,
    CommandTypes,
    CommandResult,
    validate_service_name,
    SystemCommandError,
    SystemCommandTimeoutError,
)


class SystemCtlWrapper:
    def __init__(self):
        self._allowed_actions = {ct.value for ct in CommandTypes}
        self._log = SingletonLogger().get_logger()

    @validate_service_name
    def get_service_status(self, service_name: str) -> CommandResult:
        return self._run_command(CommandTypes.STATUS, service_name)

    @validate_service_name
    def start_service(self, service_name: str) -> CommandResult:
        return self._run_command(CommandTypes.START, service_name)

    @validate_service_name
    def stop_service(self, service_name: str) -> CommandResult:
        return self._run_command(CommandTypes.STOP, service_name)

    def _run_command(self, command: CommandTypes, service: str) -> CommandResult:
        action = command.value
        timeout = 5

        cmd = f"systemctl {action} {shlex.quote(service)}"
        self._log.info(f"Running command: {cmd}")

        try:
            result = subprocess.run(
                shlex.split(cmd),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=timeout
            )
            return_code = result.returncode
            return_result = result.stdout.strip()
            self._log.info(f"Command successful ({return_code}): {return_result}")
            return CommandResult(
                status=return_code,
                stdout=return_result,
                stderr=result.stderr.strip()
            )

        except subprocess.TimeoutExpired:
            raise SystemCommandTimeoutError(command=cmd, timeout=timeout)

        except Exception as e:
            raise SystemCommandError(command=cmd, exception=e)
