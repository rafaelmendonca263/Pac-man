import sys
#import pygame
from parser import ArgParser, ConfigParser, Config
#from graphics import mlx_init
from logic import LevelManager


def main() -> None:
    arg_parser: ArgParser = ArgParser(sys.argv)
    config_file: str = arg_parser.parse_args()

    config_parser: ConfigParser = ConfigParser(config_file)
    config: Config = config_parser.get_config()

    #mlx_init()

    while True:
        # Each one of these functions will handle events in
        # their own loops with logic.EventHandler

        level_manager: LevelManager = LevelManager(config)

        # MainMenu()
        level_manager.start_level_loop()
        # PointsMenu()
        # VictoryScreen()

if __name__ == '__main__':
    main()
