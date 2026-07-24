from game.display import GameWindow
from game.display.keyboard_event import KeyboardEvent, KeyboardEventType
from game.map import Map, Tile
from game.player import Experience, Player

a = Player()
a.add_experience("xp")
n = 0

while a["xp", Experience].level < 2:
    n += a["xp", Experience].get_xp_to_next_level()
    a["xp", Experience].add_xp(a["xp", Experience].get_xp_to_next_level())

print(f"Puissance au niveau 2 : {n}")


while a["xp", Experience].level < 4:
    n += a["xp", Experience].get_xp_to_next_level()
    a["xp", Experience].add_xp(a["xp", Experience].get_xp_to_next_level())

print(f"Puissance au niveau 4 : {n}")


while a["xp", Experience].level < 18:
    n += a["xp", Experience].get_xp_to_next_level()
    a["xp", Experience].add_xp(a["xp", Experience].get_xp_to_next_level())

print(f"Puissance au niveau 18 : {n}")

map = Map.load("test.map")
print(map.tiles[0][0])  # Affiche la liste des tuiles à la position (0, 0)
map.tiles[0][0].append(Tile())
print(map.tiles[0][0])  # Affiche la liste des tuiles à la position (0, 0)
map.save("test.map")

window = GameWindow()
count = 10


def close_callback() -> bool:
    global count
    count -= 1
    if count < 5:
        window.catch_alt_f4 = True
    print(f"Count: {count}")
    return False


window.on_close = close_callback
alt_f4_nothing = KeyboardEvent('alt+f4', KeyboardEventType.DOWN)
alt_f4_nothing.add_listener(lambda event: print("Alt+F4 pressed, but window will not close."))
frog = KeyboardEvent('f+r+o+g', KeyboardEventType.DOWN)
frog.add_listener(lambda event: print("Frog key pressed."))
frog.add_listener(lambda event: window.close())
window.keyboard_manager.register(alt_f4_nothing)
window.keyboard_manager.register(frog)
window.run()
