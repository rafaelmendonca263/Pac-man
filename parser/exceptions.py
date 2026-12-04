from colorama import Fore


class ParsingError(Exception):
    def __init__(self, msg: str, err_type: str='Parsing'):
        err_msg: str = Fore.RED + f'{err_type} Error: ' + Fore.RESET + msg
        super().__init__(err_msg)


class ArgumentError(ParsingError):
    def __init__(self, msg):
        super().__init__(msg, 'Argument')
