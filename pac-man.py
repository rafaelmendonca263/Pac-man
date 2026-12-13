import sys
from parser import ArgParser, ConfigParser, Config
from graphics import mlx_init


def main() -> None:
    arg_parser: ArgParser = ArgParser(sys.argv)
    config_file: str = arg_parser.parse_args()

    config_parser: ConfigParser = ConfigParser(config_file)
    config: Config = config_parser.get_config()

#    print(
#        f'highscore_filename: {config.highscore_filename}',
#        f'levels: {' || '.join([f'width: {x} | height: {y})' for x, y in config.levels])}',
#        f'lives: {config.lives}',
#        f'pacgum: {config.pacgum}',
#        f'pp_pacgum: {config.pp_pacgum}',
#        f'pp_super_pacgum: {config.pp_super_pacgum}',
#        f'pp_ghost: {config.pp_ghost}',
#        f'seed: {config.seed}',
#        f'lv_max_time: {config.lv_max_time}',
#        sep='\n'
#    )

    mlx_init()
    while True:
        # MainMenu()
        pass

if __name__ == '__main__':
    main()
