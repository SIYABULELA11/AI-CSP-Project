import pandas as pd

#Declaring variables as a dictionary for exams with their number of students and type of exam
Variables = { 
    "CSC711": {"students": 70, "type": "Written"}, 
    "CSC712": {"students": 55, "type": "Written"},
    "CSC713": {"students": 35, "type": "Computer based"},
    "CSC714": {"students": 40, "type": "Written"},
    "CSC715": {"students": 25, "type": "Computer based"},
    "MAT701": {"students": 60, "type": "Written"},
    "STA701": {"students": 45, "type": "Written"},
    "PHY701": {"students": 30, "type": "Written"}
}

#Declaring time slots
Time_Slots = [
    "Mon 09:00", 
    "Mon 14:00", 
    "Tue 09:00", 
    "Tue 14:00", 
    "Wed 09:00"
]

#Declaring venues as a dictionary with their capacities
Venues = {
    "Hall A": {"capacity": 120},
    "Hall B": {"capacity": 80},
    "Lab 1": {"capacity": 40}
}

#Declaring domain as a list of tuples containing all possible combinations of time slots and venues
Domain = [(i,j) for i in Time_Slots for j in Venues]

#Declaring overlapping exams as a list of tuples
Overlapping_Exams = [
    ("CSC711", "CSC712"), 
    ("CSC711", "MAT701"),
    ("CSC712", "STA701"),
    ("CSC713", "CSC714"),
    ("CSC714", "MAT701"),
    ("CSC715", "PHY701"),
    ("MAT701", "STA701"),
    ("STA701", "PHY701")
]

class TimetableScheduler:
    def __init__(self):
        self.exams_list = list(Variables.keys())
        self.search_steps = 0

    def ValidAssignment (self, exam, time, venue, schedule):

        #Constraint 1: Computer based exams must be scheduled in Lab 1
        exam_type = Variables[exam]["type"]
        if exam_type == "Computer based" and venue != "Lab 1":
            return False
        
        #Constraint 2: A venue must have enough capacity for the exam assigned to it
        student_count = Variables[exam]["students"]
        if student_count > Venues[venue]["capacity"]:
            return False
 
        for scheduled_exam, (s_time, s_venue) in schedule.items():
            if time == s_time:
                
                #Constraint 3: A venue cannot host more than one exam in the same time slot
                if venue == s_venue:
                    return False
                
                #Constraint 4: Students cannot write two exams at the same time
                if (exam, scheduled_exam) in Overlapping_Exams or (scheduled_exam, exam) in Overlapping_Exams:
                    return False

        return True
    
    #Assignment function_ 1 backtrack iteration
    def Backtrack(self, timetable):
        
        if len(timetable) == len(self.exams_list):
            return timetable

        next_exam = [e for e in self.exams_list if e not in timetable][0]

        for time, venue in Domain:
            self.step_count += 1 
            if self.ValidAssignment(next_exam, time, venue, timetable):
                timetable[next_exam] = (time, venue)
                
                if (result := self.Backtrack(timetable)) is not None:
                    return result
                
                del timetable[next_exam]
                
        return None

    #Recursive backtrack until solved
    def RecursiveBacktrack(self):
        self.step_count = 0
        return self.Backtrack({})

#Output generation
if __name__ == "__main__":
    scheduler = TimetableScheduler()
    solution = scheduler.RecursiveBacktrack()

    if solution:
        print("Timetable successfully generated!")
        print(f"Search steps taken: {scheduler.step_count}")

        output = {
                exam: {"Time Slot": time, "Venue": venue} 
                for exam, (time, venue) in solution.items()
                }
        df = pd.DataFrame.from_dict(output, orient='index')

        print(f"\n{df}")

        with open("Timetable.txt", mode="w", encoding="utf-8") as file:
            file.write(f"Timetable successfully generated!\nSearch steps taken: {scheduler.step_count}\n{df}")
            print("\nTimetable saved to Timetable.txt")
    else:
        print("Error: No valid schedule could resolve constraints.")


