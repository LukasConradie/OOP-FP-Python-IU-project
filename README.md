# Python Habit Tracker
## About
Allows the user to create habits and keep track of those habits via a simple 
command-line interface. When creating a habit the user inputs the habit's name,
description, and cycle information for that habit. Cycle information indicates
the times the habit's activity must be performed within the specified timeframe.

Habit example: 
    
    Habit name: Brush teeth
    Description: Brushing teeth two times daily.
    Cycle: 2 TIMES every DAY
    
Once a habit has been created the user must record completions within the specified
timeframe in order to maintain a streak for that habit.

Users can do this in the CLI by navigating from Main Menu: 

    > Select Habit
    > Choose Habit (list of added habits will be displayed)
    > Record Completion

Users are further able to view various information about a specific habit or information
regarding all habits at once. Selecting a specific habit will display a sub menu of
actions that are:
    
    Habit Information
    Record Completion
    Delete Habit

The habit information action will display another sub menu showing various actions that
will display the relevant information. Information that can be viewed is longest streak,
current streak, basic information, when the next completion(s) are due, cycles performance
and total completed cycles.

To view information regarding all habits the user can select the menu option View All Habits.
This will take them to a sub menu which lets the user filter habits by the timescale (e.g.
display all hourly habits) or to simply display all habits. Afterwards another sub menu is
displayed with actions that will display information regarding all habits. 

The View All Habits actions include:

    Basic Information - Displays a table of all habits and their information
    Longest Streak Out of All Habits - Displays habit with the longest streak out all habits
    Habit Activity Most Due - Displays which habit's active cycle will end the soonest

Finally, users are able to delete a habit and all its records but navigating to the delete
habit action on the same sub menu as record completion. This covers about all the major 
features of this program. A simple program but able to provide value to the user.

## Installation
First clone the repository and then install the dependencies:
```shell
git clone <https://github.com/LukasConradie/OOP-FP-Python-IU-project.git>
cd <OOP-FP-Python-IU-project>

python -m pip install -r requirements.txt
```

## Usage
Open a terminal and navigate to the folder where you have saved the program using the cd
command along with the file path. Assuming all dependencies have been installed correctly
(python and the dependencies listed in requirements.txt) the following commands can be
run depending on the terminal being used.

If using a git bash terminal:
```shell
python main.py

or

winpty python main.py
```
If using windows command prompt:
```shell
python main.py
```
Note from author: For a Mac computer running python main.py or python3 main.py in a bash
terminal should work based on sources but this cannot be verified due to lacking a Mac
for testing.

If you see the following in the terminal the program has started successfully:

    Welcome to Habits!
    ? What do you want to do? (Use arrow keys)
        Add Habit
        View All Habits
        Select Habit
        Exit

The user can navigate from here on through the menus using the arrow keys and selecting
the relevant action that they want to perform.
## Tests
There are three unit-test scripts, one for each core script of the program. Before running
the tests ensure that the dependencies have been installed same as before. The commands
should be the same for all terminals this time except for the python3 differance on Mac.

To run all tests:
```shell
python -m unittest

or

python -m unittest discover
```
To run specific test files:
```shell
python -m unittest tests/test_habit.py

or

python -m unittest tests/test_db.py


or

python -m unittest tests/test_analyse.py
```

End.