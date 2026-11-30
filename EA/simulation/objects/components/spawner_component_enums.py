import enum
class SpawnerType(enum.Int):
    GROUND = 0
    SLOT = 1
    INTERACTION = 2

class SpawnLocation(enum.Int):
    SPAWNER = 0
    PORTAL = 1

class SpawnResult(enum.Int):
    SUCCESS = 0
    FAILED_BY_LIMIT = 1
    FAILED_BY_CHANCE = 2
    FAILED_BY_TUNING = 3
    FAILED_BY_TEST = 4
