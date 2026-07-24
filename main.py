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
