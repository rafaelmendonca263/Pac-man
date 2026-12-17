from .maze_builder import Maze
from graphics import Display


def main() -> None:
    maze = Maze()

    print(Display.print_maze(maze))


if __name__ == '__main__':
    main()
