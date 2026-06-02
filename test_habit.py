import sqlite3
import unittest
from datetime import datetime, timedelta

from db import create_tables
from habit import Habit
from db import fetch_habit, return_completions

class TestHabitClass(unittest.TestCase):
    def setUp(self):
        """
        Setup function for TestHabit class. Creates an in memory sqlite3 database before each test and creates the
        relevant tables with create_tables(). Additionally, creates a sample habit for testing purposes.

        :return: None
        """
        self.db = sqlite3.connect(":memory:")
        create_tables(self.db)

        self.habit = Habit("Test_Habit","Description for Test Habit",3, "Hour", 3)

    def tearDown(self):
        """
        Teardown function for TestHabit class. Closes the sqlite3 database after each test.

        :return: None
        """
        self.db.close()

    def test_store_habit(self):
        """
        Test function for testing the habit.store() function. Attempts to store the sample habit using the store
        function and then to fetch the sample habit's database entry. Makes assertions for whether the value
        is not none and whether all the fetched information matches that sample habit's information.

        :return: None
        """
        self.habit.store(self.db)

        value = fetch_habit(self.db, self.habit.name)

        self.assertIsNotNone(value)
        self.assertEqual(value[0], self.habit.name)
        self.assertEqual(value[1], self.habit.description)
        self.assertEqual(value[2], self.habit.times)
        self.assertEqual(value[3], self.habit.timescale)
        self.assertEqual(value[4], self.habit.cycle_duration)

    def test_complete_activity(self):
        """
        Test function for testing the habit.complete_activity() function. Attempts to store the sample habit and to
        record a completion using the habit.complete_activity() function. Fetches all completion records for the sample
        habit then and gets the current datetime. Using the habit's timescale, the datetime value that the newly created
        completion should have is calculated (follows the logic that all initial records are set to the start of the
        current timeframe). Assertions check if the newly created completion record's values match the habit name, the
        datetime values match, and that the cycle_id equals zero.

        :return: None
        """
        self.habit.store(self.db)
        self.habit.complete_activity(self.db)

        value = return_completions(self.db, self.habit.name)
        start = datetime.now()
        match self.habit.timescale:
            case "Hour":
                start = start.replace(minute = 0, second = 0, microsecond = 0)
            case "Day":
                start = start.replace(hour = 0, minute = 0, second = 0, microsecond = 0)
            case "Week":
                start = start - timedelta(days = start.weekday())
                start = start.replace(hour = 0, minute = 0, second = 0, microsecond = 0)
            case "Month":
                start = start.replace(day = 1, hour = 0, minute = 0, second = 0, microsecond = 0)
            case "Year":
                start = start.replace(month = 1, day = 1, hour = 0, minute = 0, second = 0, microsecond = 0)

        self.assertIsNotNone(value)
        self.assertEqual(value[0][0], self.habit.name)
        self.assertEqual(datetime.fromisoformat(value[0][1]), start)
        self.assertEqual(value[0][2], 0)

    def test_remove_habit(self):
        """
        Test function for testing the habit.remove_habit() function. Attempts to store the sample habit in the database,
        and records a completion. The remove_habit() function is then called for the sample habit. Using the sample
        habit's name the fetch_habit and return_completions functions are called, these should return None and an empty
        list respectively. Assertions are done to check if the fetched habit value is None and whether the
        completions_value is [].

        :return: None
        """
        self.habit.store(self.db)
        self.habit.complete_activity(self.db)

        self.habit.remove_habit(self.db)

        habit_value = fetch_habit(self.db, self.habit.name)
        completions_value = return_completions(self.db, self.habit.name)

        self.assertEqual(habit_value,None)
        self.assertEqual(completions_value,[])

if __name__ == '__main__':
    unittest.main()
