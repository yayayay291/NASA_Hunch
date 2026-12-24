import csv
import time
import random


from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional


SLEEP_HRS = 8.5
PRE_SLEEP_HRS = 2
RECOVERY_HRS = 1.5
NAP_MINUTES = 26
CAFFEINE_CUTOFF = 8
NAP_AFTER_WAKE_HRS = 7
NAP_BUFFER_HRS = 4
SLEEP_AID_MIN = 30
EMERGENCY_NAP_MIN = 20


USE_24_HR = True


#Pranavi: Sleep Record Class
@dataclass
class SleepRecord:
    sleep_start: Optional[datetime] = None
    sleep_end: Optional[datetime] = None
    idealSleepHours: float = 8.5


    #The typing import is seriously helpful.


    def sleep_duration(self):
        if self.sleep_start is None or self.sleep_end is None:
            return 0.0
        sleepduration = self.sleep_end - self.sleep_start
        if sleepduration.total_seconds() < 0:
            sleepduration += timedelta(days=1)
        return sleepduration.total_seconds()/3600


    def lost_sleep(self):
        lostsleep = self.idealSleepHours - self.sleep_duration()


        if lostsleep > 0:
            return lostsleep
        else:
            return 0.0


    def all_nighter(self):
        return self.sleep_duration() == 0.0


#Sahana: Time Utility Functions
def get_time(text):
    cleaned = text.strip().upper().replace("AM", " AM").replace("PM", " PM")
    cleaned = " ".join(cleaned.split())
    for fmt in ("%H:%M", "%I:%M %p", "%I %p"):
        try:
            return datetime.strptime(cleaned, fmt)
        except ValueError:
            pass
    raise ValueError(f"Could not read time: {text!r}")


def show_time(t):
    return t.strftime("%H:%M") if USE_24_HR else t.strftime("%I:%M %p")


def ask_yes_no(prompt):
    while True:
        answer = input(f"{prompt} (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please enter y or n.")


def ask_time(prompt):
    while True:
        try:
            return get_time(input(prompt))
        except ValueError:
            example = "22:00" if USE_24_HR else "10:00 PM"
            print(f"Please enter a time like {example}.")


def build_schedule(sleep, nap, sleep_aid):
    wake = sleep + timedelta(hours=SLEEP_HRS)
    pre_sleep = sleep - timedelta(hours=PRE_SLEEP_HRS)
    recovery_end = wake + timedelta(hours=RECOVERY_HRS)
    next_sleep = sleep + timedelta(hours=24)
    caffeine_cutoff = next_sleep - timedelta(hours=CAFFEINE_CUTOFF)


#Sahana: Schedule Functions
    rows = [
        ("Wake", show_time(wake), "", "Bright light"),
        ("Recovery", show_time(wake), show_time(recovery_end), ""),
        ("Caffeine window", show_time(recovery_end),
         show_time(caffeine_cutoff), ""),
    ]


    if nap:
        nap_start = wake + timedelta(hours=NAP_AFTER_WAKE_HRS)
        nap_end = nap_start + timedelta(minutes=NAP_MINUTES)
        latest_end = next_sleep - timedelta(hours=NAP_BUFFER_HRS)


        if nap_end > latest_end:
            nap_end = latest_end
            nap_start = nap_end - timedelta(minutes=NAP_MINUTES)


        if nap_start >= recovery_end:
            rows.append(("Nap", show_time(nap_start), show_time(nap_end), ""))
        else:
            rows.append(("Nap", "", "", "Skipped (no safe gap before sleep)"))


    rows.append(("Pre-sleep", show_time(pre_sleep), show_time(sleep),
                 "Dim lights"))


    if sleep_aid:
        aid_time = sleep - timedelta(minutes=SLEEP_AID_MIN)
        rows.append(("Sleep aid", show_time(aid_time), "", "Only if approved"))


    rows.append(("Sleep", show_time(sleep), show_time(wake),
                 "Dark, cool room"))
    return rows


def print_schedule(name, rows):
    header = ("Event", "Start", "End", "Notes")
    widths = [max(len(str(r[i])) for r in rows + [header]) for i in range(4)]
    print(f"\n{name}")
    for r in [header] + rows:
        print("  ".join(str(c).ljust(w) for c, w in zip(r, widths)).rstrip())
    print()


#Khushi: Fatigue Score Function
def calculate_fatigue(record,
                      reaction_time):
    score = 100


    score -= record.lost_sleep() * 10


    if record.all_nighter():
        score -= 40


    if reaction_time > 500:
        score -= 15


    return max(0, round(score))


#Khushi: Vigilance Test Function
def vigilance_test():


    input("Press Enter to begin")


    delay = random.randint(2,6)


    time.sleep(delay)


    print("CLICK NOW!")


    start = time.time()


    input()


    end = time.time()


    reaction = (end-start)*1000


    print(f"{reaction:.0f} ms")


    return reaction


#Sahana: Emergency Alertness Function
def emergency_alertness(start):
    nap_end = start + timedelta(minutes=EMERGENCY_NAP_MIN)
    print("\nEmergency alertness:")
    print("Caffeine:      ", show_time(start))
    print(f"{EMERGENCY_NAP_MIN}-minute nap: ", show_time(start),
          "-", show_time(nap_end))


#Khushi: Feedback Loop Function
def log_daily_feedback():


    adherence = input(
        "Did you follow schedule? (y/n): "
    )


    while True:
        try:
            alertness = int(
                input("Alertness score 1-10: ")
            )
            if 1 <= alertness <= 10:
                break
            print("Please enter a number between 1 and 10.")
       
        except ValueError:
            print("Please enter a number.")


    with open("feedback.csv",
              "a",
              newline="") as file:


        writer = csv.writer(file)


        writer.writerow([
            datetime.now(),
            adherence,
            alertness
        ])


#Khushi: Light Guidance Function
def light_guidance(fatigue):


    if fatigue >= 80:
        print("Light Guidance:")
        print("30 min bright light after waking.")
        print("Dim lights 2 hrs before sleep.")


    elif fatigue >= 60:
        print("Light Guidance:")
        print("45 min bright light after waking.")
        print("Extra daytime light exposure.")


    elif fatigue >= 40:
        print("Light Guidance:")
        print("60 min bright light after waking.")
        print("Additional mid-shift light session.")


    elif fatigue >= 20:
        print("Light Guidance:")
        print("60 min bright light.")
        print("Add nap and workload review.")


    else:
        print("Light Guidance:")
        print("Critical fatigue.")
        print("Prioritize recovery sleep.")


#Khushi: Exercise Guidance Function
def exercise_guidance(fatigue):


    if fatigue >= 80:
        print("Exercise Guidance:")
        print("20-30 min moderate exercise.")


    elif fatigue >= 60:
        print("Exercise Guidance:")
        print("20 min aerobic exercise.")


    elif fatigue >= 40:
        print("Exercise Guidance:")
        print("10-20 min light exercise.")


    elif fatigue >= 20:
        print("Exercise Guidance:")
        print("Light stretching or walking only.")


    else:
        print("Exercise Guidance:")
        print("Avoid strenuous exercise.")
        print("Focus on recovery.")


#Khushi: Fatigue Recommendations Function
def fatigue_recommendations(fatigue):


    print("\nFatigue Recommendations:")


    if fatigue >= 80:
        print("Schedule acceptable.")
        print("Follow normal sleep plan.")


    elif fatigue >= 60:
        print("Consider an additional short nap.")
        print("Increase daytime light exposure.")


    elif fatigue >= 40:
        print("Recommend scheduled nap.")
        print("Avoid unnecessary workload increases.")
        print("Extend sleep opportunity tonight.")


    elif fatigue >= 20:
        print("High fatigue detected.")
        print("Recovery sleep strongly recommended.")
        print("Use caution during critical operations.")


    else:
        print("Critical fatigue level.")
        print("Immediate recovery sleep recommended.")
        print("Review schedule before mission activities.")


#Khushi: Earth Delay Simulation
def send_to_earth(message):


    print("Sending message...")


    time.sleep(3)


    print("Earth received:")


    print(message)


#Khushi: Sleep Shift Planner Function
def sleep_shift_plan():


    current_sleep = float(
        input("Current sleep time (24-hour format, e.g. 22 for 22:00): ")
    )


    target_sleep = float(
        input("Target sleep time (24-hour format): ")
    )


    days_available = int(
        input("Days available for adjustment: ")
    )


    difference = (target_sleep - current_sleep) % 24


    if difference > 12:
        difference -= 24


    if days_available <= 0:
        print("Days available must be greater than 0.")
        return


    shift_per_day = difference / days_available


    if abs(shift_per_day) > 2:
        print(
            "\nWARNING: This exceeds the NASA guideline "
            "of 2 hours per sleep period."
        )


    print("\nRecommended Sleep Shift Plan:")


    for day in range(1, days_available + 1):


        adjusted_time = (
            current_sleep + shift_per_day * day
        ) % 24


        print(
            f"Day {day}: Sleep at {adjusted_time:.1f}:00"
        )


#Sahana: CSV Functions
def load_crew_from_csv(path):
    crew = []
    yes = ("y", "yes", "true", "1")
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            try:
                crew.append((
                    row["name"].strip(),
                    get_time(row["sleep_time"]),
                    row["nap"].strip().lower() in yes,
                    row["sleep_aid"].strip().lower() in yes,
                ))
            except (KeyError, ValueError) as err:
                print(f"Skipping bad row {row}: {err}")
    return crew


def save_schedules_to_csv(path, schedules):
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        for name, rows in schedules.items():
            writer.writerow([name])
            writer.writerow(["Event", "Start", "End", "Notes"])
            writer.writerows(rows)
            writer.writerow([])


#Sahana (Khushi Edits): Main Save Functions
def main():
    schedules = {}
    current_record = None
    print("Crew Sleep Schedule Planner")


    while True:
        print()
        print("1) Add a crewmember")
        print("2) Load Crew from CSV")
        print("3) Record Sleep")
        print("4) Calculate Fatigue Score")
        print("5) Vigilance Test")
        print("6) Emergency Alertness Plan")
        print("7) Feedback")
        print("8) Save Schedule")
        print("9) Send Message to Earth")
        print("10) Sleep Shift Planner")
        print("11) Quit")
        choice = input("Choose an option: ").strip()


        if choice == "1":
            name = input("Crewmember name: ").strip() or "Crewmember"
            sleep = ask_time("Planned sleep time: ")
            nap = ask_yes_no("Include a nap?")
            aid = ask_yes_no("Include an approved sleep aid reminder?")
            schedules[name] = build_schedule(sleep, nap, aid)
            print_schedule(name, schedules[name])


        elif choice == "2":
            path = input("CSV file path: ").strip()
            try:
                for name, sleep, nap, aid in load_crew_from_csv(path):
                    schedules[name] = build_schedule(sleep, nap, aid)
                    print_schedule(name, schedules[name])
            except FileNotFoundError:
                print(f"File not found: {path}")


        elif choice == "3":
            sleep_start = ask_time("Sleep start time: ")
            sleep_end = ask_time("Sleep end time: ")
            current_record = SleepRecord()
            current_record.sleep_start = sleep_start
            current_record.sleep_end = sleep_end


            print("Sleep Duration", round(current_record.sleep_duration(), 2), "hours")
            print("Lost Sleep", round(current_record.lost_sleep(), 2), "hours")


        elif choice == "4":
            if current_record is None:
                print("Please record sleep first.")


            else:
                reaction = vigilance_test()
                fatigue = calculate_fatigue(current_record, reaction)
                print("Fatigue Score:", fatigue, "/100")
                fatigue_recommendations(fatigue)
                light_guidance(fatigue)
                exercise_guidance(fatigue)


        elif choice == "5":
            reaction = vigilance_test()
       
        elif choice == "6":
            emergency_alertness(ask_time("Start time for emergency plan: "))


        elif choice == "7":
            log_daily_feedback()


        elif choice == "8":
            if not schedules:
                print("No schedules to save yet.")
            else:
                path = input("Save as (e.g. schedules.csv): ").strip()
                save_schedules_to_csv(path or "schedules.csv", schedules)
                print("Saved.")


        elif choice == "9":
            message = input("Message: ")
            send_to_earth(message)
       
        elif choice == "10":
            sleep_shift_plan()


        elif choice == "11":
            break


        else:
            print("Please choose 1-11.")


if __name__ == "__main__":
    main()




