import sqlite3
import unittest
from datetime import datetime
from db import create_tables, add_habit, record_completion, return_habits, return_completions, fetch_habit, delete_habit


class TestDataBaseFunctions(unittest.TestCase):
    def setUp(self):
        """
        Setup function for TestDataBaseFunctions class. Creates an in memory sqlite3 database before each test and
        creates the relevant tables with create_tables().

        :return: None
        """
        self.db = sqlite3.connect(":memory:")
        create_tables(self.db)

    def tearDown(self):
        """
        Teardown function for TestDataBaseFunctions class. Closes the sqlite3 database after each test.
        :return: None
        """
        self.db.close()

    def test_add_fetch_habit(self):
        """
        Test function for testing the db.add_habit() and db.fetch_habit functions. Using sample data, the add_habit()
        function is called to add a habit to the database. fetch_habit() is called to get the information for the newly
        added habit. Assertions test if the fetched value is not none, and whether all the relevant information matches
        the sample habit.

        :return: None
        """
        add_habit(self.db, "Test_Habit_1", "Test Data For Unit Testing", 3, "Hour", 1)
        test_habit = fetch_habit(self.db, "Test_Habit_1")

        self.assertIsNotNone(test_habit)
        self.assertEqual(test_habit[0], "Test_Habit_1")
        self.assertEqual(test_habit[1], "Test Data For Unit Testing")
        self.assertEqual(test_habit[2], 3)
        self.assertEqual(test_habit[3], "Hour")
        self.assertEqual(test_habit[4], 1)

    def test_record_return_completion(self):
        """
        Test function for testing the db.record_completion() and db.return_completions() functions. A list of sample
        habits is provided. Each habit is added to the database and a completion is recorded for it using the
        record_completion() function. Completions for the given habit are fetched using the return_completion()
        function. Assertions are then made for the given habit to check if one completion was returned and whether all
        the relevant information equals the expected information.

        :return: None
        """
        sample_data = [
            ("Test_Habit_1", "Test Data For Unit Testing", 3, "Hour", 1),
            ("Test_Habit_2", "Test Data For Unit Testing", 3, "Day", 1),
            ("Test_Habit_3", "Test Data For Unit Testing", 3, "Week", 1),
            ("Test_Habit_4", "Test Data For Unit Testing", 3, "Month", 1),
            ("Test_Habit_5", "Test Data For Unit Testing", 3, "Year", 1),
        ]
        for habit in sample_data:
            add_habit(self.db, habit[0], habit[1], habit[2], habit[3], habit[4])
            record_completion(self.db, habit[0], habit[3], 0)

            completions = return_completions(self.db, habit[0])
            self.assertEqual(len(completions), 1)
            self.assertEqual(completions[0][0], habit[0])
            self.assertEqual(completions[0][2], 0)
            timestamp = datetime.fromisoformat(completions[0][1])

            match habit[3]:
                case "Hour":
                    self.assertEqual(timestamp.minute, 0)
                    self.assertEqual(timestamp.second, 0)
                    self.assertEqual(timestamp.microsecond, 0)
                case "Day":
                    self.assertEqual(timestamp.hour, 0)
                    self.assertEqual(timestamp.minute, 0)
                    self.assertEqual(timestamp.second, 0)
                    self.assertEqual(timestamp.microsecond, 0)
                case "Week":
                    self.assertEqual(timestamp.weekday(), 0)
                    self.assertEqual(timestamp.hour, 0)
                    self.assertEqual(timestamp.minute, 0)
                    self.assertEqual(timestamp.second, 0)
                    self.assertEqual(timestamp.microsecond, 0)
                case "Month":
                    self.assertEqual(timestamp.day, 1)
                    self.assertEqual(timestamp.hour, 0)
                    self.assertEqual(timestamp.minute, 0)
                    self.assertEqual(timestamp.second, 0)
                    self.assertEqual(timestamp.microsecond, 0)
                case "Year":
                    self.assertEqual(timestamp.month, 1)
                    self.assertEqual(timestamp.day, 1)
                    self.assertEqual(timestamp.hour, 0)
                    self.assertEqual(timestamp.minute, 0)
                    self.assertEqual(timestamp.second, 0)
                    self.assertEqual(timestamp.microsecond, 0)

    def test_delete_habit(self):
        """
        Test function for testing the db.delete_habit() function. Adds a sample habit to the database and records a
        completion for it. Calls the delete function for the given habit using delete_habit(). Using the sample habit
        information, fetch_habit and return_completions are called. Assertions are made to check that the fetched habit
        information equals none and that completions equals an empty list.

        :return: None
        """
        add_habit(self.db, "Test_Habit_Delete", "Test Data For Unit Testing", 3, "Hour", 1)
        record_completion(self.db, "Test_Habit_Delete", "Hour", 0)
        delete_habit(self.db, "Test_Habit_Delete")

        test_habit = fetch_habit(self.db, "Test_Habit_Delete")
        completions = return_completions(self.db, "Test_Habit_Delete")

        self.assertEqual(test_habit,None)
        self.assertEqual(completions,[])

    def test_return_habits(self):
        """
        Test function for testing the db.return_habits() function. Provides a list of sample habits' information. Each
        habit is added to the database. The amount of habits added for each timescale differs and the test will check if
        the expected amount of habits is returned when filtering according to timescale. For every value in the
        timescale list, return_habits is called with the current timescale being passed. Assertions then check if the
        length of the returned habits list matches the expected amount.

        :return: None
        """
        sample_data = [
            ("Test_Habit_1", "Test Data For Unit Testing", 1, "Hour", 2),
            ("Test_Habit_2", "Test Data For Unit Testing", 3, "Day", 1),
            ("Test_Habit_3", "Test Data For Unit Testing", 2, "Day", 3),
            ("Test_Habit_4", "Test Data For Unit Testing", 5, "Week", 2),
            ("Test_Habit_5", "Test Data For Unit Testing", 2, "Week", 1),
            ("Test_Habit_6", "Test Data For Unit Testing", 4, "Week", 1),
            ("Test_Habit_7", "Test Data For Unit Testing", 1, "Month", 5),
            ("Test_Habit_8", "Test Data For Unit Testing", 1, "Month", 3),
            ("Test_Habit_9", "Test Data For Unit Testing", 6, "Month", 1),
            ("Test_Habit_10", "Test Data For Unit Testing", 1, "Month", 1),
            ("Test_Habit_11", "Test Data For Unit Testing", 4, "Year", 1),
            ("Test_Habit_12", "Test Data For Unit Testing", 1, "Year", 5),
            ("Test_Habit_13", "Test Data For Unit Testing", 1, "Year", 3),
            ("Test_Habit_14", "Test Data For Unit Testing", 6, "Year", 1),
            ("Test_Habit_15", "Test Data For Unit Testing", 1, "Year", 1)
        ]
        for habit in sample_data:
            add_habit(self.db, habit[0], habit[1], habit[2], habit[3], habit[4])

        timescale = ["Hour","Day","Week","Month","Year","All"]
        for x in timescale:
            habits = return_habits(self.db, x)
            match x:
                case "Hour":
                    self.assertEqual(len(habits), 1)
                case "Day":
                    self.assertEqual(len(habits), 2)
                case "Week":
                    self.assertEqual(len(habits), 3)
                case "Month":
                    self.assertEqual(len(habits), 4)
                case "Year":
                    self.assertEqual(len(habits), 5)
                case "All":
                    self.assertEqual(len(habits), 15)

if __name__ == '__main__':
    unittest.main()
