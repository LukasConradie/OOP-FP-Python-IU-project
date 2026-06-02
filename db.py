import sqlite3
from datetime import date, datetime, timedelta


def get_db(name = "main.db"):
    """
    Connects to a sqlite database, calls the create_tables() function to create tables for the database.

    :param name: Name of the database being connected to. Default is "main.db".
    :return: Returns the database.
    """
    db = sqlite3.connect(name)
    create_tables(db)
    return db


def create_tables(db):
    """
    Creates the habits and completions tables for the given database. habits Table's columns matches the habit class's
    attributes. completions Table has a column for the habit being recorded's name, a column for the date timestamp
    when the completion was recorded, and a column for the cycle's id that the completion was recorded in (e.g. cycle 1
    ,2 , 3, etc.).

    :param db: Database for which tables will be created.
    :return: None
    """
    cur = db.cursor()

    # stores habits
    cur.execute("""CREATE TABLE IF NOT EXISTS habits (
        name TEXT PRIMARY KEY,
        description TEXT,
        times INTEGER,
        cycle_timescale TEXT,
        cycle_duration INTEGER)""")

    # records all completions of a habit with a timestamp
    cur.execute("""CREATE TABLE IF NOT EXISTS completions (
        habit_name TEXT,
        date_timestamp DATETIME,
        cycle_id INTEGER,
        FOREIGN KEY (habit_name) REFERENCES habits(name))""")

    db.commit()

def add_habit(db, name, description, times, cycle_timescale, cycle_duration):
    """
    Inserts passed values into the habits table.

    :param db: Database that will be used.
    :param name: Habit name.
    :param description: Habit description.
    :param times: Habit times attribute.
    :param cycle_timescale: Habit timescale attribute.
    :param cycle_duration: Habit cycle_duration attribute.
    :return: None
    """
    cur = db.cursor()
    cur.execute("INSERT INTO habits VALUES (?, ?, ?, ?, ?)", (name, description, times, cycle_timescale, cycle_duration,))
    db.commit()

def record_completion(db, habit_name, habit_timescale, cycle_id):
    """
    Inserts a completion record into the completions table for the given habit. Cycle_id 0 is reserved for the first
    completion record of a habit, this record is added when the habit is created - i.e. the creation timestamp. If the
    id is 0 then the start of the current time frame (based on the timescale attribute) is used date_timestamp column,
    otherwise the current time is passed. This means that every habit will always be created on the start of the time
    frame when it is created (i.e. start of the hour, day, week, month, year).

    :param db: Database that will be used.
    :param habit_name: Name of the habit for which to record a completion.
    :param habit_timescale: Habit timescale attribute.
    :param cycle_id: Current cycle id.
    :return: None
    """
    if cycle_id != 0:
        cur = db.cursor()
        cur.execute("INSERT INTO completions VALUES (?, ?, ?)", (habit_name, datetime.now(), cycle_id))
        db.commit()
    else:
        start = datetime.now()
        match habit_timescale:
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
        cur = db.cursor()
        cur.execute("INSERT INTO completions VALUES (?, ?, ?)", (habit_name, start, cycle_id))
        db.commit()

def delete_habit(db, habit_name):
    """
    Deletes a habit's information and all its completions from both respective tables.

    :param db: Database that will be used.
    :param habit_name: Habit to be deleted's name.
    :return: None
    """
    cur = db.cursor()
    cur.execute("DELETE FROM habits WHERE name = ?", (habit_name,))
    cur.execute("DELETE FROM completions WHERE habit_name = ?", (habit_name,))
    db.commit()

def return_habits(db,timescale):
    """
    This function will return all rows from the habit table filtered by timescale. Timescale can be "All", "Hour",
    "Day", "Week", "Month", "Year". Returns * from habits if timescale == "All", otherwise returns habits with
    cycle_timescale matching timescale.

    :param db: Database that will be used.
    :param timescale: Requested habits based on timescale. (e.g. everything, only hourly habits, etc.).
    :return: Returns list of tuples (list of rows) with fetchall().
    """
    cur = db.cursor()
    if timescale == "All":
        cur.execute("SELECT * FROM habits")
    else:
        cur.execute("SELECT * FROM habits WHERE cycle_timescale = ?", (timescale,))
    return cur.fetchall()

def return_completions(db, habit_name):
    """
    Returns all the completions for a given habit ordered by date_timestamp in desc order from the completions table.

    :param db: Database that will be used.
    :param habit_name: Habit name for which to fetch completions.
    :return: Returns list of tuples (list of rows) with fetchall().
    """
    cur = db.cursor()
    cur.execute("SELECT * FROM completions WHERE habit_name = ? ORDER BY date_timestamp DESC", (habit_name,))
    return cur.fetchall()

def fetch_habit(db, habit_name):
    """
    Fetches the given habit's information from the habits table.

    :param db: Database that will be used.
    :param habit_name: Habit's name for which to fetch its information.
    :return: Returns a tuple containing a single row's information.
    """
    cur = db.cursor()
    cur.execute("SELECT * FROM habits WHERE name = ?", (habit_name,))
    return cur.fetchone()