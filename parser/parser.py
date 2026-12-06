import re as regex
import json5
from typing import Any
from .exceptions import ArgumentError, DataExtractionError
from .models import Config


class ArgParser:
    def __init__(self, args: list[str]) -> None:
        self.args = args

    def parse_args(self) -> str:
        allowed_regex: str = r'[A-Za-z0-9._-]+'

        if len(self.args) != 2:
            raise ArgumentError('Only one additional argument must be passed.')

        config_file: str = self.args[1]
        if (
            len(config_file) <= 4 or
            not config_file[0].isalnum() or
            not config_file.endswith('.json') or
            not regex.fullmatch(
                allowed_regex,
                config_file[:len(config_file) - 4]
            )
        ):
            raise ArgumentError(f'Invalid config file name: {config_file}')

        return config_file


class ConfigParser:
    def __init__(self, config_file: str) -> None:
        self.config_file: str = config_file
        self.config: Config

    def get_config(self) -> Config:
        file_content: dict[str, Any]
        try:
            with open(self.config_file) as file:
                content = file.read()

            content = "\n".join(
                line for line in content.splitlines()
                if not line.lstrip().startswith("#")
            )

            file_content = json5.loads(content)
        except FileNotFoundError:
            raise DataExtractionError(f'File {self.config_file} was not found')
        except PermissionError:
            raise DataExtractionError(
                f'File {self.config_file} is missing permissions'
            )

        return Config.model_validate(file_content)
