import sqlite3
import unittest
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta

from analyse import (
    timedelta_value,
    most_due_all,
    longest_total_streak,
    determine_cycles,
    cycle_id,
    completions_per_cycle,
    current_streak,
    longest_streak,
    next_check_due,
    total_completions,
    cycle_overview
)
from db import create_tables, return_habits, delete_habit, fetch_habit, return_completions
from habit import Habit

class TestAnalyseFunctions(unittest.TestCase):
    def setUp(self):
        """
        Setup function for TestAnalyseFunctions class. Creates an in memory sqlite3 database before each test and
        creates the relevant tables with create_tables(). Additionally, creates a list of tuples with each tuple
        containing habit information. Loops through the sample_data list and stores each habit in the database as well
        as record a completion for each habit.

        :return: None
        """
        self.db = sqlite3.connect(":memory:")
        create_tables(self.db)

        self.sample_data = [
            ("Test_Habit_1", "Test Data For Unit Testing", 3, "Hour", 1),
            ("Test_Habit_2", "Test Data For Unit Testing", 3, "Day", 1),
            ("Test_Habit_3", "Test Data For Unit Testing", 3, "Week", 1),
            ("Test_Habit_4", "Test Data For Unit Testing", 3, "Month", 1),
            ("Test_Habit_5", "Test Data For Unit Testing", 3, "Year", 1),
        ]

        for sample in self.sample_data:
            habit = Habit(*sample)
            habit.store(self.db)
            habit.complete_activity(self.db)

    def tearDown(self):
        """
        Teardown function for TestAnalyseFunctions class. Closes the sqlite3 database after each test.

        :return: None
        """
        self.db.close()

    def test_timedelta_value(self):
        """
        Test function for testing the analyse.timedelta_value() function. Loops through a list of timescale values. For
        each value the timedelta_value function is called along with an int value. Depending on the case, an assertion
        is then made whether the returned value equals the expected time- or relative- delta value.

        :return: None
        """
        timescales = ['Hour', 'Day', 'Week', 'Month', 'Year']
        for timescale in timescales:
            match timescale:
                case "Hour":
                    value = timedelta_value(timescale,3)
                    self.assertEqual(value, timedelta(hours = 3))
                case "Day":
                    value = timedelta_value(timescale,3)
                    self.assertEqual(value, timedelta(days = 3))
                case "Week":
                    value = timedelta_value(timescale,3)
                    self.assertEqual(value, timedelta(weeks = 3))
                case "Month":
                    value = timedelta_value(timescale,3)
                    self.assertEqual(value, relativedelta(months = 3))
                case "Year":
                    value = timedelta_value(timescale,3)
                    self.assertEqual(value, relativedelta(years = 3))

    def test_most_due_all(self):
        """
        Test function for testing the analyse.most_due_all() function. In order to check if the habit with the soonest
        due date is returned, a list of timescales will be looped through. At the start of each loop all habits are
        fetched and a list of habit objects are created. The given sample data is sorted from the smallest timescale
        to the largest, at the end of each loop the first value from the sample database is deleted, ensuring the
        smallest was removed. An assertion is then made to check if the most due habit's timescale equals the current
        timescale iteration (i.e. smallest timescale habit should always be most due in this test.).

        :return: None
        """
        timescales = ['Hour', 'Day', 'Week', 'Month', 'Year']

        for timescale in timescales:
            habits = return_habits(self.db, 'All')
            habits_list = []
            for habit in habits:
                habit_obj = Habit(*habit)
                habits_list.append(habit_obj)

            most_due = most_due_all(self.db, habits_list)
            most_due_habit = fetch_habit(self.db, most_due[0])
            self.assertEqual(most_due_habit[3], timescale)

            delete_habit(self.db, most_due[0])

    def test_longest_total_streak(self):
        """
        Test function for testing the analyse.longest_total_streak() function. Records completions for the first habit
        from the sample data to give it a streak of 1. Creates a list of object from all habits in the database and then
        calls longest_total_streak with the list. Assertions are made if the returned value has a streak of 1 and that
        the name matches the habit's name which completions were recorded for.

        :return: None
        """
        habit = Habit(*self.sample_data[0])
        for x in range(0, habit.times):
            habit.complete_activity(self.db)

        habits = return_habits(self.db, 'All')
        habits_list = []
        for x in habits:
            habit_obj = Habit(*x)
            habits_list.append(habit_obj)

        longest = longest_total_streak(self.db, habits_list)
        self.assertEqual(longest[0], 1)
        self.assertEqual(longest[1].name, habit.name)

    def test_determine_cycles(self):
        """
        Test function for testing the analyse.determine_cycles() function. Loops through each sample habit and fetches
        its completion records which should be 1. Using the current sample habit's information and the records fetched,
        determine_cycles is called and an assertion is made if the returned value is a float, greater than 0 and less
        than 1. Since each habit is still in the first cycle, a value between 0 and 1 is expected.

        :return: None
        """
        for sample in self.sample_data:
            habit = Habit(*sample)
            records = return_completions(self.db, habit.name)
            value = determine_cycles(records, habit.timescale, habit.cycle_duration)
            self.assertIsInstance(value, float)
            self.assertGreaterEqual(value, 0)
            self.assertLess(value, 1)

    def test_cycle_id(self):
        """
        Test function for testing the analyse.cycle_id() function. Loops through each sample habit and calls cycle_id
        for the given habit. Since each habit has 1 completion recorded already, the returned cycle_id value should
        equal 1. An assertion is made to check if the returned value equals 1.

        :return: None
        """
        for sample in self.sample_data:
            habit = Habit(*sample)
            value = cycle_id(self.db, habit)
            self.assertEqual(value, 1)


    def test_completions_per_cycle(self):
        """
        Test function for testing the analyse.completions_per_cycle() function. Loops through each sample habit and
        records habit.times amount of completions for each habit. Completions are fetched for the given habit which is
        used to call completions_per_cycle which returns a dictionary. Asserts are made if the dict(key = 0) equals 1
        (creation record) and whether dict(key = 1) equals 3 (all habit samples have been hardcoded to require 3
        completions).

        :return: None
        """
        for sample in self.sample_data:
            habit = Habit(*sample)
            for x in range(0, habit.times):
                habit.complete_activity(self.db)
            records = return_completions(self.db, habit.name)
            value = completions_per_cycle(records)
            self.assertEqual(value[0], 1)
            self.assertEqual(value[1], 3)

    def test_current_streak(self):
        """
        Test function for testing the analyse.current_streak() function. Loops through each sample habit and records
        enough completions to equal habit.times. Current_streak is called for the given habit and an assertion is made
        if the returned value equals 1, i.e. current streak is 1.

        :return: None
        """
        for sample in self.sample_data:
            habit = Habit(*sample)
            for x in range(0, habit.times):
                habit.complete_activity(self.db)
            value = current_streak(self.db, habit)
            self.assertEqual(value, 1)


    def test_longest_streak(self):
        """
        Test function for testing the analyse.longest_streak() function. Loops through each sample habit and records
        enough completions to equal habit.times. Longest_streak is called for the given habit and an assertion is made
        if the returned value equals 1, i.e. longest streak is 1.

        :return: None
        """
        for sample in self.sample_data:
            habit = Habit(*sample)
            for x in range(0, habit.times):
                habit.complete_activity(self.db)
            value = longest_streak(self.db, habit)
            self.assertEqual(value, 1)



    def test_next_check_due(self):
        """
        Test function for testing the analyse.next_check_due() function. Loops through each sample habit and calls
        next_check_due for each and fetches the completions for the given habit. The earliest record (i.e. first
        completion for each habit) and the habit's cycle length is used to calculate the expected cycle end (i.e. due
        date). Assertions are made if the required completions equal the sample habit's times attribute, and that the
        returned date equals the calculated date.

        :return: None
        """
        for sample in self.sample_data:
            habit = Habit(*sample)

            value = next_check_due(self.db, habit)
            records = return_completions(self.db, habit.name)

            earliest_record = datetime.fromisoformat(records[0][1])
            cycle_length = timedelta_value(habit.timescale, 1)

            if habit.timescale in ["Hour","Day","Week"]:
                cycle_end = earliest_record + (cycle_length * 1)
            elif habit.timescale == "Month":
                cycle_end = earliest_record + relativedelta(months = cycle_length.months * 1)
            else:
                cycle_end = earliest_record + relativedelta(years = cycle_length.years * 1)

            self.assertEqual(value[0], 3)
            self.assertIsNotNone(value[1])
            self.assertEqual(value[1], cycle_end)

    def test_total_completions(self):
        """
        Test function for testing the analyse.total_completions() function. Loops through each sample habit and records
        enough completions to equal habit.times. Calls total_completions for the given habit and asserts if the returned
        value equals 1 (i.e. a total of 1 completed cycles).

        :return: None
        """
        for sample in self.sample_data:
            habit = Habit(*sample)
            for x in range(0, habit.times):
                habit.complete_activity(self.db)

            value = total_completions(self.db, habit)

            self.assertEqual(value, 1)

    def test_cycle_overview(self):
        """
        Test function for testing the analyse.cycle_overview() function. Loops through each sample habit and records
        enough completions to equal habit.times. Call cycle_overview for the given habit and asserts if the returned
        value's first index is a list, and whether the completions in that list match habit.times (3). For the second
        index of the returned value an assertion is made if it equals 100 (i.e. 3/3 completions for all cycles excluding
        cycle 0, thus a completion average of 100%).

        The same code is run again following this to test for bonus completions (i.e. completions > habit.times). Three
        more completions are recorded and the same assertions are made except the percentage is tested to be 200% (i.e.
        6/3 completions).

        :return: None
        """
        for sample in self.sample_data:
            habit = Habit(*sample)
            for x in range(0, habit.times):
                habit.complete_activity(self.db)

            value = cycle_overview(self.db, habit)
            self.assertIsInstance(value[0], list)
            self.assertEqual(value[0][0][2], 3)
            self.assertEqual(value[1], 100)

            for x in range(0, habit.times):
                habit.complete_activity(self.db)

            value = cycle_overview(self.db, habit)
            self.assertIsInstance(value[0], list)
            self.assertEqual(value[0][0][2], 6)
            self.assertEqual(value[1], 200)


if __name__ == '__main__':
    unittest.main()
