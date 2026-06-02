from math import floor
from db import return_completions
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta


def timedelta_value(timescale, duration):
    """
        This function is used internally by the analyse.py script. It calculates a usable time/relative delta value
        based on the habit's timescale and cycle-duration attributes. This delta value is used in calculating the
        length of a habit's cycle (e.g. 3 hours long, 3 years long, etc.).

        :param timescale: Habit's timescale attribute.
        :param duration: Habit's cycle duration attribute.
        :return: returns a time-delta or relative-delta value.
    """
    return_value = 0
    match timescale:
        case "Hour":
            return_value = timedelta(hours = duration)
        case "Day":
            return_value = timedelta(days = duration)
        case "Week":
            return_value = timedelta(weeks = duration)
        case "Month":
            return_value = relativedelta(months = duration)
        case "Year":
            return_value = relativedelta(years = duration)

    return return_value

def most_due_all(db, habits):
    """
    Calculates and returns the due date that will occur the soonest out of all the given habits.

    :param db: Database where the habits and completions are stored, only passed to next_check_due() function here.
    :param habits: List of habit objects.
    :return: Returns a list most_due[habit name, completions required by due date, due date]
    """
    most_due = ['', '', '']
    #for each habit call next_check_due. Compares the date-value between value and most_due, smallest i.e. latest one is saved in most_due.
    for habit in habits:
        value = next_check_due(db, habit) #returns [completions due, due date]
        if most_due == ['', '', ''] or value[1] < most_due[2]:
            most_due[0] = habit.name
            most_due[1] = value[0]
            most_due[2] = value[1]

    return most_due

def longest_total_streak(db, habits):
    """
    Calculates and returns the habit with the longest streak out of all the given habits.

    :param db: Database where the habits and completions are stored, only passed to longest_streak() function here.
    :param habits: List of habit objects.
    :return: Returns a list l_total_streak[streak length, habit]
    """
    l_total_streak = [0,'']
    #for each habit call longest_streak. L_total_streak saves the habit and the habit's streak. Habit with the longest streak is returned.
    for habit in habits:
        value = longest_streak(db, habit) #returns an integer value
        if value > l_total_streak[0]:
            l_total_streak[0] = value
            l_total_streak[1] = habit

    return l_total_streak

def determine_cycles(records, timescale, duration):
    """
    Calculates the amount of cycles that have occurred since the creation of a habit until now.

    :param records: List of tuples. Each tuple contains a completion's information (i.e. habit_name, date, cycle_id).
    :param timescale: Habit's timescale. Used to perform correct date calculations.
    :param duration: Habit's cycle duration. Used to calculate the length of a cycle.
    :return: Returns a float value that represents the amount of cycles that have occurred since the earliest_record until current_time.
    """
    #fetches the earliest record from the given records for a habit.
    earliest_record = datetime.fromisoformat(min(record[1] for record in records))
    current_time = datetime.now()
    cycle_length = timedelta_value(timescale, duration)

    #depending on timescale executes the relevant calculation.
    if timescale == "Hour" or timescale == "Day" or timescale == "Week":
        #calculates time difference divided by the cycle length which results in a positive float.
        time_since = (current_time - earliest_record) / cycle_length
    #month and year calculations require relativedelta usage.
    #for month, get the time difference, normalize it to months, then divide it by cycle_length's month value. resulting in a positive float.
    elif timescale == "Month":
        diff = relativedelta(current_time, earliest_record)
        time_since = ((diff.years * 12) + diff.months) / cycle_length.months
    #for year, get the time difference, then divide its year value by cycle_length's year value. resulting in a positive float.
    else:
        diff = relativedelta(current_time, earliest_record)
        time_since = diff.years / cycle_length.years

    #the float value indicates the amount of cycles that have passed since habit creation, starting from 0.
    #e.g. if created in the current hour and the hour has not elapsed yet, time_since will be greater than 0 and smaller than 1, meaning the habit is in cycle 1.
    return time_since

def cycle_id(db, habit):
    """
    Calculates and returns the cycle id for the currently active cycle. Since a record is always recorded on creation
    the first cycled is set to 0 and ignores the (total_cycles + 1) logic. If a record already exists (i.e. the creation
    record) the cycle id is calculated based on the total cycles thus far.

    :param db: Database to fetch completions from.
    :param habit: Habit to calculate cycle_id for.
    :return: Returns the cycle id as an integer value.
    """
    records = return_completions(db, habit.name)
    #if no records exist the cycle id is automatically 0. Only the creation record has this ID.
    if len(records) == 0:
        return_value = 0
    #cycle id is used to indicate the most current cycle. given float (e.g. 0.8 i.e. cycle 1) is floored and incremented by 1.
    #New completions being recorded will always be given the most current cycle ID.
    else:
        total_cycles = determine_cycles(records, habit.timescale, habit.cycle_duration)
        return_value = floor(total_cycles) + 1

    return return_value

def completions_per_cycle(records):
    """
    Calculates and returns the completions for each cycle that has at least one recorded completion. Loops through all records and if the record's
    cycle_id matches the dictionary key that dictionary entry's value is increased by one.

    :param records: List of tuples. Each tuple contains a completion's information (i.e. habit_name, date, cycle_id).
    :return: Returns the completion dictionary.
    """
    completions_dict = {}
    for record in records:
        #cycle id is saved in record[2]
        record_cycle_id = record[2]
        #if a record has the cycle id it means it has a completion, thus a dictionary entry is created and its value incremented.
        #subsequent records with the same ID further increments the dict entry.
        completions_dict[record_cycle_id] = completions_dict.get(record_cycle_id, 0) + 1
    #return example: dict{cycle 1: 3 completions, cycle 3: 2 completions, cycle 4: 1 completion, cycle 7: 3 completions, etc}
    return completions_dict

def current_streak(db, habit):
    """
    Calculates and returns the current streak for the given habit.

    :param db: Database to be used.
    :param habit: Habit for which to calculate the current streak.
    :return: Returns the current streak as an integer value.
    """
    records = return_completions(db, habit.name)
    streak = 0
    #if no records exist a current streak cannot exist and thus 0 is returned.
    if len(records) <= 1:
        return streak
    else:
        #gets the current cycle and completions_dict, calculating the completions for each cycle starting from the current one.
        current_cycle = cycle_id(db, habit)
        completions_dict = completions_per_cycle(records)
        #a dict entry is created for every cycle ever via this loop and if one does not exist already its completions are 0 by default (completions_per_cycle on returns cycles with completions).
        #compares dict{x: completion} to habit.times, if the number of completions are equal to or greater than habit.times the streak is incremented.
        #if a dict entry's completions is zero it breaks the streak and current streak is returned.
        for x in range(current_cycle, 0, -1):
            if completions_dict.get(x, 0) >= habit.times:
                streak += 1
            else:
                break

    return streak

def longest_streak(db, habit):
    """
    Calculates and returns the longest streak so far for the given habit.

    :param db: Database to be used.
    :param habit: Habit for which to calculate the longest streak.
    :return: Returns the longest streak as an integer value.
    """
    records = return_completions(db, habit.name)
    l_streak = 0
    c_streak = 0

    if len(records) <= 1:
        return l_streak
    else:
        #similar logic to current streak function, except instead of breaking on completions != times the current streak is reset to 0.
        current_cycle = cycle_id(db, habit)
        completions_dict = completions_per_cycle(records)

        for x in range(current_cycle, 0, -1):
            if completions_dict.get(x, 0) >= habit.times and x != 0:
                c_streak += 1
                l_streak = max(l_streak, c_streak)
            else:
                c_streak = 0

    return l_streak

def next_check_due(db, habit):
    """
    Calculates and returns the date for which x number of completions must be completed in order to not miss completing
    that cycle, in other words, the next due date for the given habit.

    :param db: Database to be used.
    :param habit: Habit object for which to calculate the next due date.
    :return: Returns a list [completions required, end date of the active cycle (i.e. due cycle)]
    """
    #gets records, earliest record, current cycle, and cycle length.
    records = return_completions(db, habit.name)
    earliest_record = datetime.fromisoformat(min(record[1] for record in records))
    current_cycle = cycle_id(db, habit)
    cycle_length = timedelta_value(habit.timescale, habit.cycle_duration)

    if len(records) <= 1:
        active_cycle = current_cycle
        completions_required = habit.times
    else:
        #checks if the current cycle has been completed yet (i.e. completions == habit.times), if so the due date must be calculated for the next upcoming cycle.
        #otherwise the due i.e. the end date, is calculated for the current cycle and the remaining completions are calculated.
        completions_dict = completions_per_cycle(records)
        if completions_dict.get(current_cycle, 0) >= habit.times:
            active_cycle = current_cycle + 1
            completions_required = habit.times
        else:
            active_cycle = current_cycle
            completions_required = habit.times - completions_dict.get(current_cycle, 0)

    #depending on timescale the relevant date calculations are performed to calculate the end date of the due (active) cycle.
    #active cycle value indicates the total amount of cycles (e.g. cycle 15 is due next, so 15)
    #the earliest record is when the habit was created (a date value)
    #cycle length which is either relative or time delta data is multiplied with the active cycle to find a time total (e.g. 15 days)
    #time total + earliest record gives the end date of the active cycle. (e.g. 15 days + 15 January = 30 January)
    timescale = habit.timescale
    if timescale == "Hour" or timescale == "Day" or timescale == "Week":
        cycle_end = earliest_record + (cycle_length * active_cycle)
    elif timescale == "Month":
        cycle_end = earliest_record + relativedelta(months = cycle_length.months * active_cycle)
    else:
        cycle_end = earliest_record + relativedelta(years = cycle_length.years * active_cycle)

    return [completions_required, cycle_end]

def total_completions(db, habit):
    """
    Calculates and returns the total number of completed cycles, a cycle counts as completed if the number of
    completions with that cycle_id equals habit.times.

    :param db: Database to be used.
    :param habit: Habit object to calculate total completions for.
    :return: Returns the number of completed cycles as an integer value.
    """
    #similar functionality to current and longest functions except it only calculates the total number of completed cycles
    records = return_completions(db, habit.name)
    completions = 0
    if len(records) == 0:
        return completions
    else:
        current_cycle = cycle_id(db, habit)
        completions_dict = completions_per_cycle(records)

        for x in range(current_cycle, 0, -1):
            if completions_dict.get(x, 0) >= habit.times:
                completions += 1

    return completions

def cycle_overview(db, habit):
    """
    Calculates and returns the cycle overview for a habit. The overview includes a list of all cycles, each cycle's
    start and end time, the number of completions recorded in a cycle, and an overall average completion percentage for
    the habit.

    :param db: Database to be used.
    :param habit: Given habit to calculate cycle overview for.
    :return: Returns a list [(Cycle, start and end of cycle, completions recorded for cycle),Completion average percentage]
    """
    #gets records and earliest record
    records = return_completions(db, habit.name)
    earliest_record = datetime.fromisoformat(min(record[1] for record in records))
    #returns an empty list if there is one or fewer records
    if len(records) <= 1:
        return []
    else:
        #gets current cycle and completions dict
        current_cycle = cycle_id(db, habit)
        completions_dict = completions_per_cycle(records)
        completions_sum = 0
        cycles_list = []
        #loops from the current cycle backwards to before cycle 0.
        for x in range(current_cycle, 0, -1):
            #for each cycle calculate start date and end date, similar logic to next due date calculation.
            timescale = habit.timescale
            cycle_length = timedelta_value(timescale, habit.cycle_duration)

            if timescale == "Hour" or timescale == "Day" or timescale == "Week":
                cycle_end = earliest_record + (cycle_length * x)
                cycle_start = earliest_record + (cycle_length * (x-1))
            elif timescale == "Month":
                cycle_end = earliest_record + relativedelta(months=cycle_length.months * x)
                cycle_start = earliest_record + relativedelta(months=cycle_length.months * (x-1))
            else:
                cycle_end = earliest_record + relativedelta(years=cycle_length.years * x)
                cycle_start = earliest_record + relativedelta(years=cycle_length.years * (x-1))

            #append cycle's name, start-end date, and its completions to cycles_list.
            start_end_time = f"{cycle_start.strftime("%Y-%m-%d %H:%M:%S")} to {cycle_end.strftime("%Y-%m-%d %H:%M:%S")}"
            cycles_list.append([x, start_end_time, completions_dict.get(x, 0)])
            #adds the completion percentage of the current cycle to completions_sum.
            completions_sum += (completions_dict.get(x, 0)/habit.times) * 100

        #average completion percentage (sum of all cycles' completion percentage divided by the total number of cycles)
        percentage = (completions_sum / current_cycle)
    return [cycles_list, percentage]