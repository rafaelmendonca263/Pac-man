import string
from colorama import Fore
from parser import ArgParser, ArgumentError


class ParserTests:
    def __init__(self) -> None:
        self.intended: str = Fore.GREEN + 'Intended' + Fore.RESET + ' | '
        self.unexpected: str = Fore.RED + 'Unexpected' + Fore.RESET + ' | '

    def arg_ammount(self) -> None:
        print(Fore.YELLOW + ' == Testing ammount of arguments ==\n' + Fore.RESET)
        parser: ArgParser = ArgParser(['program_name', 'arg1', 'trash'])
        try:
            parser.parse_args()
        except ArgumentError as e:
            print(self.intended + f'Error caught: {e}')
        else:
            print(self.unexpected + 'Error was supposed to happen!')
        print()

    def file_name(self) -> None:
        test_chars = (
            string.printable
            + string.ascii_letters
            + string.digits
        )

        print(Fore.YELLOW + ' == Testing input file name ==\n' + Fore.RESET)
        tests: list[tuple[str, bool]] = [
            ('', False),
            ('a', False),
            ('abcde', False),
            ('.json', False),
            ('json', False),
            ('something.json ', False),
            ('something.json1', False),
            ('a.json', True),
            ('json.json', True),
            ('file name.json', False),
            ('file_name.json', True),
            ('filename.json', True)
        ]
        for test, valid in tests:
            parser: ArgParser = ArgParser(['program_name', test])
            prefix: str = self.intended
            msg: str = 'No error occurred'

            print(f'{test}:\t', end='')
            try:
                parser.parse_args()
            except ArgumentError as e:
                if valid:
                    prefix = self.unexpected
                print(prefix + f'Error caught: {e}')
            else:
                if not valid:
                    prefix = self.unexpected
                    msg = 'Error was supposed to happen!'

                print(prefix + msg)

        test_chars: str = '!@#$%^&*()+={}[]|:;"\'<>,?/~`\\ '
        for char in test_chars:
            try:
                parser = ArgParser(['program_name', char + '.json'])
                parser.parse_args()
            except ArgumentError as e:
                continue
            else:
                print(self.unexpected + f'Invalid char was accepted: {char}')

        print()
