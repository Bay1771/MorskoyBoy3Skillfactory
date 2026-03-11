import random
from typing import List, Tuple, Set


# Исключения
class BoardException(Exception):
    pass


class OutOfBoundsException(BoardException):
    pass


class AlreadyShotException(BoardException):
    pass


class PlacementException(BoardException):
    pass


# Класс корабля
class Ship:
    def __init__(self, coords: List[Tuple[int, int]]):
        if not coords:
            raise ValueError("Корабль должен иметь хотя бы одну координату")
        self.coords = coords  # список кортежей (row, col) 1-based
        self.hits: Set[Tuple[int, int]] = set()

    def is_hit(self, shot: Tuple[int, int]) -> bool:
        return shot in self.coords

    def register_hit(self, shot: Tuple[int, int]):
        if self.is_hit(shot):
            self.hits.add(shot)

    def is_sunk(self) -> bool:
        return set(self.coords) == self.hits


# Класс доски
class Board:
    SIZE = 6

    def __init__(self, hide_ships: bool = False):
        self.hide_ships = hide_ships
        self.ships: List[Ship] = []
        self.shots: Set[Tuple[int, int]] = set()  # куда стреляли
        # поле для отображения: None - неизвестно, 'T' - промах, 'X' - попадание
        self.grid = [[None for _ in range(self.SIZE)] for _ in range(self.SIZE)]

    def in_bounds(self, r: int, c: int) -> bool:
        return 1 <= r <= self.SIZE and 1 <= c <= self.SIZE

    def neighbors(self, r: int, c: int) -> List[Tuple[int, int]]:
        res = []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                nr, nc = r + dr, c + dc
                if (dr != 0 or dc != 0) and self.in_bounds(nr, nc):
                    res.append((nr, nc))
        return res

    def can_place(self, coords: List[Tuple[int, int]]) -> bool:
        # Все координаты в пределах и не пересекаются с другими кораблями
        for (r, c) in coords:
            if not self.in_bounds(r, c):
                return False
            # нельзя ставить рядом (включая диагонали)
            for nr, nc in [(r, c)] + self.neighbors(r, c):
                for ship in self.ships:
                    if (nr, nc) in ship.coords:
                        return False
        return True

    def place_ship(self, ship: Ship):
        if not self.can_place(ship.coords):
            raise PlacementException("Невозможно разместить корабль в указанных координатах")
        self.ships.append(ship)

    def random_place_all(self):
        # Требуемые корабли: 1x3, 2x2, 4x1
        lengths = [3] + [2, 2] + [1, 1, 1, 1]
        for length in lengths:
            placed = False
            attempts = 0
            while not placed and attempts < 200:
                attempts += 1
                if length == 1:
                    r = random.randint(1, self.SIZE)
                    c = random.randint(1, self.SIZE)
                    coords = [(r, c)]
                else:
                    orientation = random.choice(['h', 'v'])
                    if orientation == 'h':
                        r = random.randint(1, self.SIZE)
                        c = random.randint(1, self.SIZE - length + 1)
                        coords = [(r, c + i) for i in range(length)]
                    else:
                        r = random.randint(1, self.SIZE - length + 1)
                        c = random.randint(1, self.SIZE)
                        coords = [(r + i, c) for i in range(length)]
                if self.can_place(coords):
                    self.place_ship(Ship(coords))
                    placed = True
            if not placed:
                raise PlacementException("Не удалось автоматически разместить все корабли; попробуйте перезапустить")

    def receive_shot(self, r: int, c: int) -> str:
        if not self.in_bounds(r, c):
            raise OutOfBoundsException("Выстрел за пределами доски")
        shot = (r, c)
        if shot in self.shots:
            raise AlreadyShotException("В эту клетку уже стреляли")
        self.shots.add(shot)
        # проверяем попадание
        for ship in self.ships:
            if ship.is_hit(shot):
                ship.register_hit(shot)
                self.grid[r - 1][c - 1] = 'X'
                return 'hit' if not ship.is_sunk() else 'sunk'
        self.grid[r - 1][c - 1] = 'T'
        return 'miss'

    def all_sunk(self) -> bool:
        return all(ship.is_sunk() for ship in self.ships)

    def display(self, show_ships: bool = True) -> List[str]:
        # Возвращает список строк для печати доски
        header = "   | " + " | ".join(str(i) for i in range(1, self.SIZE + 1)) + " |"
        lines = [header, ""]
        for r in range(1, self.SIZE + 1):
            row_cells = []
            for c in range(1, self.SIZE + 1):
                cell = self.grid[r - 1][c - 1]
                if cell == 'X':
                    ch = 'X'
                elif cell == 'T':
                    ch = 'T'
                else:
                    # нет выстрела сюда
                    if show_ships and any((r, c) in ship.coords for ship in self.ships):
                        ch = '■'
                    else:
                        ch = 'О'
                row_cells.append(ch)
            lines.append(f"{r} | " + " | ".join(row_cells) + " |")
        return lines

    def display_for_opponent(self) -> List[str]:
        # Для показа противнику: скрываем корабли
        header = "   | " + " | ".join(str(i) for i in range(1, self.SIZE + 1)) + " |"
        lines = [header, ""]
        for r in range(1, self.SIZE + 1):
            row_cells = []
            for c in range(1, self.SIZE + 1):
                cell = self.grid[r - 1][c - 1]
                if cell == 'X':
                    ch = 'X'
                elif cell == 'T':
                    ch = 'T'
                else:
                    ch = 'О'
                row_cells.append(ch)
            lines.append(f"{r} | " + " | ".join(row_cells) + " |")
        return lines


# Вспомогательная функция для печати двух досок рядом
def print_two_boards(player_board: Board, enemy_board: Board):
    left = player_board.display(show_ships=True)
    right = enemy_board.display_for_opponent()
    # выровнять по строкам
    max_lines = max(len(left), len(right))
    for i in range(max_lines):
        l = left[i] if i < len(left) else ""
        r = right[i] if i < len(right) else ""
        print(f"{l:<30}    {r}")


# Парсер ввода координат вида "3 4" или "C4" (поддерживается только "r c")
def parse_input(s: str) -> Tuple[int, int]:
    parts = s.strip().split()
    if len(parts) != 2:
        raise ValueError("Введите две цифры: номер строки и номер столбца, разделённые пробелом (например: 3 4)")
    r, c = int(parts[0]), int(parts[1])
    return r, c


# Игровой цикл
def play():
    print("Морской бой 6x6. Введите координаты как: строка столбец (например: 3 4).")
    player_board = Board(hide_ships=False)
    enemy_board = Board(hide_ships=True)
    # Размещаем корабли случайно
    player_board.random_place_all()
    enemy_board.random_place_all()

    # Для ИИ: список возможных ходов
    ai_possible = [(r, c) for r in range(1, Board.SIZE + 1) for c in range(1, Board.SIZE + 1)]
    random.shuffle(ai_possible)

    turn = 0  # 0 - ход игрока, 1 - ход ИИ
    while True:
        print("\nВаша доска".ljust(30) + "    " + "Доска противника")
        print_two_boards(player_board, enemy_board)
        if turn == 0:
            # ход игрока
            try:
                s = input("\nВаш ход (строка столбец): ")
                r, c = parse_input(s)
                result = enemy_board.receive_shot(r, c)
            except ValueError as ve:
                print("Ошибка ввода:", ve)
                continue
            except BoardException as be:
                print("Ошибка хода:", be)
                continue
            except Exception as e:
                print("Непредвиденная ошибка:", e)
                continue

            if result == 'miss':
                print("Промах (T). Ход переходит противнику.")
                turn = 1
            elif result == 'hit':
                print("Попадание! (X). Вы можете ходить ещё.")
            elif result == 'sunk':
                print("Корабль потоплен! (X). Вы можете ходить ещё.")
            if enemy_board.all_sunk():
                print("\nПоздравляю — вы разгромили флот противника!")
                print_two_boards(player_board, enemy_board)
                break
        else:
            # ход ИИ
            # выбираем случайную неиспользованную клетку
            while ai_possible:
                r, c = ai_possible.pop()
                try:
                    result = player_board.receive_shot(r, c)
                    print(f"\nПротивник стреляет в {r} {c} -> ", end="")
                    if result == 'miss':
                        print("Промах (T). Ваш ход.")
                        turn = 0
                    elif result == 'hit':
                        print("Попадание! (X). Противник ходит ещё.")
                        turn = 1
                    elif result == 'sunk':
                        print("Корабль потоплен! (X). Противник ходит ещё.")
                        turn = 1
                    break
                except AlreadyShotException:
                    continue
                except Exception as e:
                    print("Ошибка хода ИИ:", e)
                    break
            if player_board.all_sunk():
                print("\nК сожалению, ваш флот разгромлен. Победил ИИ.")
                print_two_boards(player_board, enemy_board)
                break


if __name__ == "__main__":
    try:
        play()
    except KeyboardInterrupt:
        print("\nИгра прервана пользователем.")
    except Exception as e:
        print("Непредвиденная ошибка в игре:", e)
