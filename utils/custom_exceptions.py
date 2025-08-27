from utils import SingletonLogger


class CustomError(Exception):
    """
    Base class for other exceptions.

    This is the base class for all custom exceptions in the project.
    """
    pass


class SystemCommandError(CustomError):
    """
    Raised when a system command fails.

    Parameters
    ----------
    command : str
        The full command string attempted.
    exception : Exception
        Standard error from the command.
    """
    def __init__(self, command: str, exception: Exception):
        self._log = SingletonLogger().get_logger()
        self.message = (f"System command failed : {command}\n"
                        f"exception: {exception}")
        SingletonLogger().get_logger().error(self.message)
        super().__init__(self.message)


class SystemCommandTimeoutError(CustomError):
    """
    Raised when a system command exceeds the allowed timeout.

    Parameters
    ----------
    command : str
        The full command string attempted.
    timeout : int
        Timeout in seconds.
    """
    def __init__(self, command: str, timeout: int):
        self.message = f"System command timed out after {timeout}s: {command}"
        SingletonLogger().get_logger().error(self.message)
        super().__init__(self.message)
