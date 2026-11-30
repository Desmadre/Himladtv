import enum
class AutoSaveSimTimeTimer(enum.Int, export=False):
    OFF = 0
    DAILY = 1
    WEEKLY = 2

class SaveReminderFrequency(enum.Int, export=False):
    OFF = 0
    SHORT = 1
    LONG = 2
    EXTRA_LONG = 3
    EXTRA_EXTRA_LONG = 4

class AutoSaveRealTimeFrequency(enum.Int, export=False):
    OFF = 0
    SHORT = 1
    LONG = 2
    EXTRA_LONG = 3
