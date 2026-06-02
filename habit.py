from db import add_habit, record_completion, delete_habit
from analyse import cycle_id

class Habit:
    def __init__(self, name: str, description: str = '', times: int = 0, timescale: str = '', cycle_duration: int = 0):
        """
        Init function for Habit class. Sets the attributes for the habit.

        :param name: Name of the habit.
        :param description: Description of the habit.
        :param times: Number of times a habit must be completed for a cycle to be completed.
        :param timescale: One of the following values 'Hour', 'Day', 'Week', 'Month', 'Year'. Sets the scale of the cycle, e.g. "every 2 HOURS".
        :param cycle_duration: How long does a cycle last, e.g. 1 hour, 3 days, 1 year, etc.
        """
        #what task?
        self.name = name
        self.description = description
        #habit cycle
        self.times = times
        self.timescale = timescale
        self.cycle_duration = cycle_duration

    def store(self, db):
        """
        Stores a habit in the database. Calls the add_habit() function from db.py and passes the habit's attributes.

        :param db: Database where habit will be stored.
        :return: None
        """
        add_habit(db, self.name, self.description, self.times, self.timescale, self.cycle_duration)

    def complete_activity(self, db):
        """
        Attains the current cycle id of the habit by calling cycle_id() from analyse.py. Calls the record_completion()
        function from db.py to save a completion for the habit in the current cycle.

        :param db: Database where habit completion will be recorded.
        :return: None
        """
        value = cycle_id(db, self)
        record_completion(db, self.name, self.timescale, value)

    def remove_habit(self, db):
        """
        Delete function for the habit. Calls delete_habit() from db.py and passes the habit's name.

        :param db: Database that habit will be removed from.
        :return: None
        """
        delete_habit(db, self.name)
