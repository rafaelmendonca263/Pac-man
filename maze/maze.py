"""Módulo do labirinto que inicializa o MazeGenerator e converte a matriz para o formato simples."""

from maze.mazegenerator import MazeGenerator


def generate_simple_maze(width: int = 21, height: int = 21, seed: int = 42) -> list[list[int]]:
    """Gera o labirinto oficial da 42 e converte os bitmasks numa matriz limpa de 1s e 0s."""
    generator = MazeGenerator(size=(width, height), perfect=False, seed=seed)
    raw_maze = generator.maze
    
    simple_maze = []
    for y, row in enumerate(raw_maze):
        new_row = []
        for x, cell_value in enumerate(row):
            # Se a célula tiver qualquer parede ativa ou for o bloco central '15' (logo da 42),
            # convertemos para 1 (Parede). Caso contrário, é 0 (Caminho livre).
            if cell_value > 0:
                new_row.append(1)
            else:
                new_row.append(0)
        simple_maze.append(new_row)
        
    return simple_maze


# Matriz global pronta a ser importada no main.py ou pelo renderer
MAZE_MATRIX = generate_simple_maze()