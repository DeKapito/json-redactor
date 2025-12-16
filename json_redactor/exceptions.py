class JsonRedactorError(Exception):
    def __init__(self, message: str, exit_code: int = 1):
        super().__init__(message)
        self.exit_code = exit_code


class InvalidJsonError(JsonRedactorError):
    def __init__(self, message: str = "Invalid JSON input", details: str = ""):
        full_message = f"{message}: {details}" if details else message
        super().__init__(full_message, exit_code=2)


class InvalidArgumentError(JsonRedactorError):
    def __init__(self, message: str):
        super().__init__(f"Invalid argument: {message}", exit_code=4)
