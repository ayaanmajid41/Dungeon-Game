import random

WIDTH = 40
HEIGHT = 15
LAST_LEVEL = 5


def make_level(level):
    # start with solid wall, then dig rooms out of it
    grid = [["#"] * WIDTH for _ in range(HEIGHT)]
    centres = []

    # one room in each section so they are spread across the map
    for section in range(4):
        w = random.randint(4, 7)
        h = random.randint(3, 6)
        left = section * 10 + random.randint(1, 9 - w)
        top = random.randint(1, HEIGHT - h - 1)

        for y in range(top, top + h):
            for x in range(left, left + w):
                grid[y][x] = "."

        centres.append((left + w // 2, top + h // 2))

    # join each room to the next one with an L shaped corridor
    for i in range(len(centres) - 1):
        x1, y1 = centres[i]
        x2, y2 = centres[i + 1]
        for x in range(min(x1, x2), max(x1, x2) + 1):
            grid[y1][x] = "."
        for y in range(min(y1, y2), max(y1, y2) + 1):
            grid[y][x2] = "."

    start = centres[0]
    stairs = centres[-1]

    free = []
    for y in range(HEIGHT):
        for x in range(WIDTH):
            if grid[y][x] == "." and x > 9 and (x, y) != stairs:
                free.append((x, y))
    random.shuffle(free)

    enemies = {}
    for _ in range(level + 1):
        enemies[free.pop()] = 3 + level  # position: health

    gold = [free.pop() for _ in range(5)]
    potions = [free.pop()]

    return grid, start, stairs, enemies, gold, potions


def draw(grid, player, stairs, enemies, gold, potions):
    print()
    for y in range(HEIGHT):
        line = ""
        for x in range(WIDTH):
            spot = (x, y)
            if spot == player:
                line += "@"
            elif spot in enemies:
                line += "E"
            elif spot in gold:
                line += "$"
            elif spot in potions:
                line += "+"
            elif spot == stairs:
                line += ">"
            else:
                line += grid[y][x]
        print(line)


def move_enemies(grid, player, enemies):
    damage = 0
    px, py = player

    for pos in list(enemies):
        x, y = pos
        distance = abs(px - x) + abs(py - y)

        if distance == 1:
            damage += random.randint(1, 3)
        elif distance <= 6:
            # try to step towards the player, sideways first
            options = []
            if px != x:
                options.append((x + (1 if px > x else -1), y))
            if py != y:
                options.append((x, y + (1 if py > y else -1)))

            for nx, ny in options:
                if grid[ny][nx] == "." and (nx, ny) not in enemies:
                    enemies[(nx, ny)] = enemies.pop(pos)
                    break

    return damage


def main():
    print("DUNGEON")
    print("Get down 5 levels and collect as much gold as you can.")
    print("@ you   E enemy   $ gold   + potion   > stairs")

    hp = 30
    score = 0
    level = 1
    grid, player, stairs, enemies, gold, potions = make_level(level)
    moves = {"w": (0, -1), "s": (0, 1), "a": (-1, 0), "d": (1, 0)}

    while True:
        draw(grid, player, stairs, enemies, gold, potions)
        print(f"Level {level}/{LAST_LEVEL}  HP {hp}  Gold {score}")

        key = input("Move (wasd, q to quit): ").strip().lower()
        if key == "q":
            print("Bye!")
            return
        if key not in moves:
            print("Type w, a, s or d then press Enter.")
            continue

        dx, dy = moves[key]
        target = (player[0] + dx, player[1] + dy)
        tx, ty = target

        if target in enemies:
            hit = random.randint(2, 5)
            enemies[target] -= hit
            print(f"You hit the enemy for {hit}.")
            if enemies[target] <= 0:
                del enemies[target]
                print("Enemy defeated!")
        elif grid[ty][tx] == "#":
            print("That's a wall.")
            continue
        else:
            player = target

        if player in gold:
            gold.remove(player)
            score += 10
        if player in potions:
            potions.remove(player)
            hp = min(30, hp + 10)
            print("You drink the potion.")

        if player == stairs:
            if level == LAST_LEVEL:
                print(f"You escaped with {score} gold. You win!")
                return
            level += 1
            grid, player, stairs, enemies, gold, potions = make_level(level)
            print("You go down the stairs...")
            continue

        damage = move_enemies(grid, player, enemies)
        if damage:
            hp -= damage
            print(f"You take {damage} damage.")
        if hp <= 0:
            print(f"You died on level {level} with {score} gold.")
            return


if __name__ == "__main__":
    main()
