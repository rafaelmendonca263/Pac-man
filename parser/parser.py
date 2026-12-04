from exceptions import ArgumentError
import re as regex


class ArgParser:
    def __init__(self, args: list[str]) -> None:
        self.args = args

    def parse_args(self) -> str:
        allowed_regex: str = r'[A-Za-z0-9._-]+'

        if len(self.args) != 2:
            raise ArgumentError('Only one additional argument must be passed.')

        config_file: str = self.args[1]
        if (
            len(config_file) < 4 or
            config_file.startswith('.') or
            not config_file.endswith('.json') or
            not regex.fullmatch(allowed_regex, config_file[:len(config_file) - 4])
        ):
            raise ArgumentError(f'Invalid config file name: {config_file}')

        return config_file
