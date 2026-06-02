import questionary
from tabulate import tabulate
from db import get_db, return_habits, fetch_habit
from habit import Habit
from analyse import next_check_due, longest_streak, current_streak, total_completions, most_due_all, longest_total_streak, cycle_overview

def all_habit_names(db):
    """
    Returns a list of habit objects created from all the habits in the database. Used to check existing habit names in
    the add_habit() function and to display all the habits in the select habit main menu action.

    :param db: Database to be used.
    :return: Returns a list of habit objects.
    """
    habits = return_habits(db,"All")
    habit_list = []
    for habit in habits:
        habit_list.append(habit[0])
    return habit_list

def add_habit(db):
    """
    Function for the main menu action add habit. Contains a set of questionary questions used to build the information
    for a habit that will be added to the given database. Also contains certain validation checks to ensure only valid
    information is added to the database.

    :param db: Database to be used.
    :return: Returns a message stating that the habit has been added to the database.
    """
    #request user input for the habit name, checks if name exists in database to avoid conflicts and errors.
    name = questionary.text("What is the name of this habit?").ask()
    habits = all_habit_names(db)
    if name in habits:
        return "This habit already exists. Returning to main menu."

    #request user input for the habit description.
    desc = questionary.text("Please describe this habit's activity.").ask()

    #request user input via selection of choices for habit timescale.
    choice = questionary.select(
        "Please select the relevant timescale for the habit's cycle.",
        choices=["Hour", "Day", "Week", "Month", "Year"]
    ).ask()
    timescale = choice

    #request user input for habit cycle duration. Checks if input is an integer and larger than 0.
    value_checked = False
    error_occurred = False
    cycle_duration = 1
    #loops until a valid value is entered, tries to convert input to int, then checks if value is larger than 0.
    #except catches value- and typeErrors (if input is not convertable to int or smaller than 1) loops does not exit.
    while not value_checked:
        if not error_occurred:
            cycle_duration = questionary.text(
                f"How often does a cycle loop? Please enter a number. Example: Every _ {timescale}(s)").ask()
        else:
            cycle_duration = questionary.text(
                "Sorry, a number is required here, please try again.").ask()
        try:
            cycle_duration = int(cycle_duration)
            if cycle_duration < 1:
                raise ValueError
        except (ValueError,TypeError):
            error_occurred = True
            continue

        value_checked = True

    #request user input for habit completion times. Checks if input is an integer and larger than 0.
    value_checked = False
    error_occurred = False
    times = 1
    #loops until a valid value is entered, tries to convert input to int, then checks if value is larger than 0.
    #except catches value- and typeErrors (if input is not convertable to int or smaller than 1) loops does not exit.
    while not value_checked:
        if not error_occurred:
            times = questionary.text(
                "How many times should the activity be completed each cycle? Please enter a number.").ask()
        else:
            times = questionary.text(
                "Sorry, a number is required here, please try again.").ask()
        try:
            times = int(times)
            if times < 1:
                raise ValueError
        except (ValueError,TypeError):
            error_occurred = True
            continue

        value_checked = True

    #builds habit, stores habit, and records a completion to record the creation date. Returns a message summarizing the habit's information.
    new_habit = Habit(str(name), str(desc), times, timescale, cycle_duration)
    new_habit.store(db)
    new_habit.complete_activity(db)
    return f"{new_habit.name}: The activity '{new_habit.description}' must be completed {new_habit.times} time(s) every {new_habit.cycle_duration} {new_habit.timescale}(s)"

def habit_information(habit, db):
    """
    Sub-Sub menu function for the habit information action that appears when calling the select_habit() function. This
    function is called within a while loop allowing the user to select different information consecutively without
    having to navigate here from the main menu after each action.

    :param habit: Given habit to request information for.
    :param db: Database to be used.
    :return: Returns the requested information based on choices selected.
    """
    #user selects what information to show or to go back to previous menu from the questionary selection list.
    action = questionary.select("Which information would you like to view?",
        choices = ["Basic Information", "Cycles Performance", "Next Due Date", "Current Streak", "Longest Streak", "Total Completions", "Back"]
    ).ask()

    return_value = ''
    #basic information action. Returns message summarizing the habit's information.
    if action == "Basic Information":
        return_value = f"{habit.name}: {habit.description} \nCycle: Complete Activity {habit.times} Time(s) Every {habit.cycle_duration} {habit.timescale}(s)"

    #cycles performance action. Returns tabulated message showing a summary of all cycles that have occurred for the habit along with the completion average.
    elif action == "Cycles Performance":
        cycles_data = cycle_overview(db, habit)
        if not cycles_data:
            return_value = "No cycles data has been recorded for this habit yet."
        else:
            cycle_table = []
            cycles_list = cycles_data[0]
            for cycle in cycles_list:
                row = [cycle[0], cycle[1], cycle[2]]
                cycle_table.append(row)
            return_value = f"{str(tabulate(cycle_table, headers=["Cycle", "Start and End time (Year-Month-Day Hour-Minute-Second)", "Completions"]))} \n\n Completion Average: {cycles_data[1]}%"

    #next due date action. Returns message showing how many completions must be recorded by the given date.
    elif action == "Next Due Date":
        due = next_check_due(db, habit)
        return_value = f"{due[0]} Completion(s) Due By End Of {due[1]}."

    #current streak action.
    elif action == "Current Streak":
        due = next_check_due(db, habit)
        c_streak = current_streak(db, habit)
        if c_streak > 0:
            return_value = f"This habit has been maintained for {c_streak * habit.cycle_duration} {habit.timescale}(s)."
        else:
            return_value = f"No streaks have been established yet. Complete this habit's activity {due[0]} time(s) by end of {due[1]} in order to start a streak."

    #longest streak action.
    elif action == "Longest Streak":
        due = next_check_due(db, habit)
        l_streak = longest_streak(db, habit)
        if l_streak > 0:
            return_value = f"The longest this habit has been maintained for is {l_streak * habit.cycle_duration} {habit.timescale}(s)."
        else:
            return_value = f"No streaks have been established yet. Complete this habit's activity {due[0]} time(s) by end of {due[1]} in order to start a streak."

    #total completions action. If a cycle's recorded completions equal the habit times attribute the total completions increase by one.
    elif action == "Total Completions":
        t_completions = total_completions(db, habit)
        if t_completions > 0:
            return_value = f"You have completed a cycle of this habit {t_completions} time(s) successfully."
        else:
            return_value = "No completions have been recorded for this habit yet."

    #back action.
    elif action == "Back":
        return_value = "Back"

    #returns a list containing the selected action and return message.
    return [action,return_value]

def action_record_completion(habit, db):
    """
    Function for the record completion action that appears when calling the select_habit() function. Calls the
    complete_activity() function on the given habit object to record a completion.

    :param habit: Given habit to record a completion for.
    :param db: Database to be used.
    :return: Returns a message stating that a completion for the habit has been recorded.
    """
    #calls habit complete_activity function.
    habit.complete_activity(db)
    return "Good job! Completion Recorded."

def delete_habit(habit, db):
    """
    Function for the delete action that appears when calling the select_habit() function. Features a confirmation
    questionary to prevent accidental deletion of habits.

    :param habit: Given habit to delete.
    :param db: Database to be used.
    :return: Returns a message describing what choice was made, either a confirmation that the habit was deleted or a
    message stating the action was cancelled.
    """
    # double checks if the user wants to delete the selected habit to prevent accidental deletion
    confirm = questionary.select(
        f"Are you sure that you want to delete the following habit: '{habit.name}'?",
        choices=["Confirm", "Cancel"]
    ).ask()
    if confirm == "Confirm":
        habit.remove_habit(db)
        return f"'{habit.name}' has been deleted."
    else:
        return "Action cancelled."

def select_habit(selected_habit,db):
    """
    Select habit submenu showing different actions that can be performed on the selected habit. This menu is placed
    within a loop in the main menu allowing the user to go back and forth from selected habit to habit information (i.e.
    you can keep going back to the 'Select a habit' point without having to return to the start of the main menu).

    :param selected_habit: Habit object that has been selected in the previous menu.
    :param db: Database to be used.
    :return: Returns the requested information based on choices selected.
    """
    #displays optional actions to perform on the selected habit (optional because user can go back at any time).
    return_value = ''
    action = questionary.select(
        f"What would you like to do with the habit: '{selected_habit.name}'?",
        choices=["Habit Information", "Record Completion", "Delete Habit", "Back"]
    ).ask()

    #Habit information action. Prompts user what information they want to see about the habit each loop until the user selects the back action.
    if action == "Habit Information":
        stop_loop_information = False
        while not stop_loop_information:
            value = habit_information(selected_habit, db)
            if value[0] == "Back":
                stop_loop_information = True
            """
            despite my effort to keep all printing functions in the main loop, I could not find a way to pass this 
            value to the main loop while also staying within the habit_information loop.
            """
            #prints selected habit information.
            print(value[1])

    #Record completion action. Calls the relevant action function.
    elif action == "Record Completion":
        return_value = action_record_completion(selected_habit, db)

    #Delete habit action. Calls the relevant action function.
    elif action == "Delete Habit":
        return_value = delete_habit(selected_habit, db)

    #Back action. Takes the user back to the previous menu.
    elif action == "Back":
        return_value = "Back"

    #returns a list containing the selected action and return message.
    return [action,return_value]

def view_all_habits_information(db,timescale):
    """
    View all habits submenu showing different kinds of information that can be shown for the given habits. This menu loops in a similar
    manner to the main menu but the looping behaviour takes place in the main menu which allows printing functions to be
    consolidated in the cli() function.

    :param db: Database to be used.
    :param timescale: Timescale to filter habits by ('All','Hour','Day','Week','Month','Year').
    :return: Returns the requested information based on choices selected.
    """
    habits = return_habits(db, timescale)
    return_value = ''
    #if there are no habits the program returns to the previous menu.
    if len(habits) == 0:
        return ["Back","No Habits Found."]
    else:
        #list of information to view regarding all habits.
        action = questionary.select("Which information would you like to view?",
            choices=["Basic Information","Longest Streak Out of All Habits", "Habit Activity Most Due", "Back"]
            ).ask()

        #creates list of habit objects to make processing more convenient.
        habits_list = []
        for habit in habits:
            habit_obj = Habit(habit[0], habit[1], habit[2], habit[3], habit[4])
            habits_list.append(habit_obj)

        #Basic information action. Returns a table containing a summary of all habits' information, including streaks and completed cycles.
        if action == "Basic Information":
            habit_table = []
            for habit in habits_list:
                row = [habit.name, habit.description, str(habit.times) + ' Time(s) every ' + str(habit.cycle_duration) + ' ' + habit.timescale + '(s)',
                       total_completions(db, habit), current_streak(db, habit), longest_streak(db, habit)]
                habit_table.append(row)
            return_value = tabulate(habit_table, headers=["Habit", "Description", "Cycle", "Completed Cycles", "Current Streak", "Longest Streak"])

        #Longest Streak Out of All Habits action. Returns a message showing the habit that has the longest streak.
        elif action == "Longest Streak Out of All Habits":
            longest = longest_total_streak(db, habits_list)
            if longest[0] == 0:
                return_value = 'No streak has been established yet.'
            else:
                return_value = f'The habit "{longest[1].name}" has been maintained the longest with a streak of {longest[0]} {longest[1].timescale}(s).'

        #Habit activity most due action. Returns a message showing the habit which has the most upcoming due date along with its next due date information
        elif action == "Habit Activity Most Due":
            most_due = most_due_all(db,habits_list)
            return_value = f'The habit "{most_due[0]}" is most due. {most_due[1]} Completion(s) due by {most_due[2]}.'

        #Back action. Takes the user back to previous menu.
        elif action == "Back":
            return_value = 'Back'

        # returns a list containing the selected action and return message.
        return [action,return_value]

def cli():
    """
    Contains the main menu loop and fetches the database that will be used throughout the program. Main menu keeps
    looping until the exit choice is selected which sets stop_loop to True, this logic is adapted throughout the other
    menus in this script.

    An attempt was made to contain all print calls to the main menu and have sub menus return the information that needs
    to be printed back to the main loop. This approach felt more professional.

    :return: None
    """
    habit_db = get_db()
    print("Welcome to Habits!")
    stop_loop = False

    while not stop_loop:
        #Main menu choices.
        choice = questionary.select(
            "What do you want to do?",
            choices = ["Add Habit","View All Habits","Select Habit","Exit"]
            ).ask()

        #Add habit action. Calls the add habit function and print its return value.
        if choice == "Add Habit":
            print(add_habit(habit_db))

        #View all habits action. Contains two loop submenus, first one requests user input to filter which habits must be shown.
        #Second loops runs within the first one, calls view_all_habits_information function and prints the selected information each loop.
        elif choice == "View All Habits":
            stop_loop_h_timescale = False
            while not stop_loop_h_timescale:
                sort = questionary.select(
                    "View habits by:",
                    choices = ["All","Hour","Day","Week","Month","Year","Back"]
                ).ask()
                if sort == "Back":
                    stop_loop_h_timescale = True
                else:
                    stop_loop_h_information = False
                    while not stop_loop_h_information:
                        value = view_all_habits_information(habit_db,sort)
                        if value[0] == "Back":
                            stop_loop_h_information = True
                        if value[1] != '':
                            print(value[1])
        #Select habit choice. Contains two loop submenus. First one displays all the habits and user must select one from it.
        #Second loop is nested within the first one, for the selected habit various actions are shown and their results printed.
        elif choice == "Select Habit":
            # display all habit names in a choice selection
            stop_loop_h_select = False

            while not stop_loop_h_select:
                choice = all_habit_names(habit_db) + ["Cancel"]
                selection = questionary.select(
                    "Please select a habit.",
                    choices = choice
                ).ask()

                if selection == choice[len(choice) - 1]: #Cancel
                    stop_loop_h_select = True
                else:
                    row = fetch_habit(habit_db, selection)
                    selected_habit = Habit(row[0], row[1], row[2], row[3], row[4])
                    stop_loop_h_actions = False
                    while not stop_loop_h_actions:
                        result = select_habit(selected_habit,habit_db)
                        if result[0] == "Back" or result[0] == "Delete Habit":
                            stop_loop_h_actions = True

                        if result[1] != '':
                            print(result[1])
        #Exit action. Closes the program.
        elif choice == "Exit":
            print("Thank you for using Habits! Goodbye!")
            stop_loop = True

if __name__ == "__main__":
    cli()

