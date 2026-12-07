"""Classe temporária de movimento para o Pac-Man."""

class Pacman:
    def __init__(self, start_x: float, start_y: float) -> None:
        self.x = start_x
        self.y = start_y
        self.direction = (0, 0)
        self.speed = 0.08  # Velocidade de movimento suave

    def set_direction(self, direction) -> None:
        self.direction = direction

    def get_direction(self):
        # Retorna a direção atual (ou a última válida para orientar a sprite)
        if self.direction != (0, 0):
            return self.direction
        return (1, 0)

    def update(self, maze_matrix) -> None:
        """Move o Pac-Man de forma simples (sem colisões complexas por agora)."""
        dx, dy = self.direction
        
        # Atualiza a posição com base na direção e velocidade
        next_x = self.x + dx * self.speed
        next_y = self.y + dy * self.speed
        
        # Conversão para índices inteiros para testar se bate numa parede ('1' ou '#' por exemplo)
        grid_x = int(next_x + 0.5)
        grid_y = int(next_y + 0.5)
        
        # Verifica se está dentro dos limites da matriz e se não é parede ('1')
        if 0 <= grid_y < len(maze_matrix) and 0 <= grid_x < len(maze_matrix[0]):
            if maze_matrix[grid_y][grid_x] != '1':  # Ajusta o caractere da parede conforme o teu labirinto
                self.x = next_x
                self.y = next_y

    def get_pixel_position(self):
        """Converte a posição lógica para píxeis (assumindo tiles de 32px)."""
        return int(self.x * 32), int(self.y * 32)