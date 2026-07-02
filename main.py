import pandas as pd
from visualizer import visualize_search_tree, print_tree_summary

class NodeTracker:
    """Tracks all nodes explored during search for visualization"""
    
    def __init__(self):
        self.nodes = []
        self.node_id = 0
        self.current_path = []  # Track the current path for parent-child relationships
    
    def add_node(self, exam, time, venue, success, backtrack=False, parent_id=None):
        """Record a node in the search tree"""
        node = {
            'id': self.node_id,
            'parent_id': parent_id,
            'exam': exam,
            'time': time,
            'venue': venue,
            'success': success,
            'backtrack': backtrack,
            'depth': len(self.current_path)  # Track depth for visualization
        }
        self.nodes.append(node)
        self.node_id += 1
        return node['id']
    
    def clear(self):
        """Reset the tracker for a new search run"""
        self.nodes = []
        self.node_id = 0
        self.current_path = []
    
    def get_total_nodes(self):
        """Return total number of nodes explored"""
        return len(self.nodes)
    
    def get_successful_nodes(self):
        """Return count of successful nodes"""
        return sum(1 for n in self.nodes if n['success'] and not n['backtrack'])
    
    def get_failed_nodes(self):
        """Return count of failed nodes"""
        return sum(1 for n in self.nodes if not n['success'] and not n['backtrack'])
    
    def get_backtrack_nodes(self):
        """Return count of backtracking nodes"""
        return sum(1 for n in self.nodes if n['backtrack'])


###############################################################


#QUESTION A: CSP FORMULATION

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
    def __init__(
        self,
        variables=None,
        overlapping_exams=None,
        time_slots=None,
        written_venue=None
    ):
        if variables is None:
            variables = Variables

        if overlapping_exams is None:
            overlapping_exams = Overlapping_Exams

        if time_slots is None:
            time_slots = Time_Slots

        self.variables = variables
        self.overlapping_exams = overlapping_exams
        self.time_slots = time_slots
        self.written_venue = written_venue
        self.domain = [
            (time, venue)
            for time in self.time_slots
            for venue in Venues
        ]
        self.exams_list = list(self.variables.keys())
        self.search_steps = 0

        self.tracker = NodeTracker() 

    def reset_tracker(self):
        self.tracker.clear()

    def ValidAssignment(self, exam, time, venue, schedule):

        #Constraint 1: Computer based exams must be scheduled in Lab 1
        exam_type = self.variables[exam]["type"]
        if exam_type == "Computer based" and venue != "Lab 1":
            return False

    
        #Constraint 2: A venue must have enough capacity for the exam assigned to it
        student_count = self.variables[exam]["students"]
        if student_count > Venues[venue]["capacity"]:
            return False

        for scheduled_exam, (s_time, s_venue) in schedule.items():
            if time == s_time:

                #Constraint 3: A venue cannot host more than one exam in the same time slot
                if venue == s_venue:
                    return False

                #Constraint 4: Students cannot write two exams at the same time
                if (exam, scheduled_exam) in self.overlapping_exams or (scheduled_exam, exam) in self.overlapping_exams:
                    return False
        
        # Constraint 5: All written exams must be scheduled in Hall B
        if (
            exam_type == "Written"
            and self.written_venue is not None
            and venue != self.written_venue             
        ):
            return False
        
        return True
    
    #QUESTION B: CSP SOLVER IMPLEMENTATION

    #Assignment function_ 1 backtrack iteration
    def Backtrack(self, timetable, parent_id=None):
        if len(timetable) == len(self.exams_list):
            return timetable

        next_exam = [e for e in self.exams_list if e not in timetable][0]

        for time, venue in self.domain:
            self.search_steps += 1
            
            # Check if assignment is valid
            if self.ValidAssignment(next_exam, time, venue, timetable):
                # Assignment is valid - record successful node
                timetable[next_exam] = (time, venue)
                node_id = self.tracker.add_node(
                    next_exam, time, venue, 
                    success=True, 
                    backtrack=False, 
                    parent_id=parent_id
                )

                # Recurse
                result = self.Backtrack(timetable, node_id)
                if result is not None:
                    return result

                # If we get here, this path led to failure - record backtrack
                self.tracker.add_node(
                    next_exam, time, venue, 
                    success=False, 
                    backtrack=True, 
                    parent_id=parent_id
                )
                del timetable[next_exam]
            else:
                # Assignment failed immediately - record failed node
                self.tracker.add_node(
                    next_exam, time, venue, 
                    success=False, 
                    backtrack=False, 
                    parent_id=parent_id
                )

        return None

    #QUESTION C: SEARCH STRATEGIES    

    #Creating the valid starting domain for each exam
    def InitialDomains(self):
        
        domains = {}

        for exam in self.exams_list:
            domains[exam] = []

            for time, venue in self.domain:

                if self.ValidAssignment(exam, time, venue, {}):
                    domains[exam].append((time, venue))

        return domains

    #Counting the number of unassigned overlapping exams
    def UnassignedNeighbours(self, exam, timetable):
        degree = 0

        for first_exam, second_exam in self.overlapping_exams:

            if first_exam == exam and second_exam not in timetable:
                degree = degree + 1

            elif second_exam == exam and first_exam not in timetable:
                degree = degree + 1

        return degree

    #Using MRV and the Degree Heuristic to select the next exam
    def SelectExamMRV(self, timetable, domains):
        
        selExam = None
        
        selDomainSize = None
        
        selDegree = -1

        for exam in self.exams_list:
            if exam in timetable:
                continue

            domainSize = len(domains[exam])
            degree = self.UnassignedNeighbours(exam, timetable)

            if selExam is None:
                selExam = exam
                selDomainSize = domainSize
                selDegree = degree

            elif domainSize < selDomainSize:
                selExam = exam
                selDomainSize = domainSize
                selDegree = degree

            elif domainSize == selDomainSize and degree > selDegree:
                selExam = exam
                selDegree = degree

        return selExam

    #Removing invalid values from the remaining exam domains
    def ForwardCheck(self, timetable, domains, assigned_exam):
        
        updatedDomains = {}

        for exam in domains:
            if exam == assigned_exam:
                continue

            updatedDomains[exam] = []

            for time, venue in domains[exam]:
                if self.ValidAssignment(exam, time, venue, timetable):
                    updatedDomains[exam].append((time, venue))

            if exam not in timetable and len(updatedDomains[exam]) == 0:
                return None

        return updatedDomains

    #Improved Backtracking using MRV, Degree Heuristic and Forward Checking
    def ImprovedBacktrack(self, timetable, domains, parent_id=None):
        if len(timetable) == len(self.exams_list):
            return timetable

        nextExam = self.SelectExamMRV(timetable, domains)

        for time, venue in domains[nextExam]:
            self.search_steps += 1

            if self.ValidAssignment(nextExam, time, venue, timetable):
                timetable[nextExam] = (time, venue)
                node_id = self.tracker.add_node(
                    nextExam, time, venue, 
                    success=True, 
                    backtrack=False, 
                    parent_id=parent_id
                )

                updatedDomains = self.ForwardCheck(
                    timetable,
                    domains,
                    nextExam
                )

                if updatedDomains is not None:
                    result = self.ImprovedBacktrack(
                        timetable,
                        updatedDomains,
                        node_id
                    )

                    if result is not None:
                        return result

                # Backtrack - record this
                self.tracker.add_node(
                    nextExam, time, venue, 
                    success=False, 
                    backtrack=True, 
                    parent_id=parent_id
                )
                del timetable[nextExam]
            else:
                # Failed assignment
                self.tracker.add_node(
                    nextExam, time, venue, 
                    success=False, 
                    backtrack=False, 
                    parent_id=parent_id
                )

        return None

    #Counting how many options a value removes from the remaining exams
    def CountValueImpact(self, exam, time, venue, timetable, domains):
        
        impact = 0
        
        timetable[exam] = (time, venue)

        for other_exam in domains:
            if other_exam == exam or other_exam in timetable:
                continue

            for other_time, other_venue in domains[other_exam]:
                
                if not self.ValidAssignment(
                    other_exam,
                    other_time,
                    other_venue,
                    timetable
                ):
                    impact += 1

        del timetable[exam]
        
        return impact

    #Ordering values using the Least Constraining Value heuristic
    def OrderValuesLCV(self, exam, timetable, domains):
        
        valueImpact = []

        for time, venue in domains[exam]:
            
            impact = self.CountValueImpact(
                exam,
                time,
                venue,
                timetable,
                domains
            )
            valueImpact.append(((time, venue), impact))

        valueImpact.sort(key=lambda item: item[1])

        orderedValues = []

        for value, impact in valueImpact:
            orderedValues.append(value)

        return orderedValues

    #Improved backtracking using MRV, Degree Heuristic, Forward Checking and LCV
    def LCVBacktrack(self, timetable, domains, parent_id=None):
        if len(timetable) == len(self.exams_list):
            return timetable

        nextExam = self.SelectExamMRV(timetable, domains)
        orderedValues = self.OrderValuesLCV(nextExam, timetable, domains)

        for time, venue in orderedValues:
            self.search_steps += 1

            if self.ValidAssignment(nextExam, time, venue, timetable):
                timetable[nextExam] = (time, venue)
                node_id = self.tracker.add_node(
                    nextExam, time, venue, 
                    success=True, 
                    backtrack=False, 
                    parent_id=parent_id
                )

                updatedDomains = self.ForwardCheck(
                    timetable,
                    domains,
                    nextExam
                )

                if updatedDomains is not None:
                    result = self.LCVBacktrack(
                        timetable,
                        updatedDomains,
                        node_id
                    )

                    if result is not None:
                        return result

                self.tracker.add_node(
                    nextExam, time, venue, 
                    success=False, 
                    backtrack=True, 
                    parent_id=parent_id
                )
                del timetable[nextExam]
            else:
                self.tracker.add_node(
                    nextExam, time, venue, 
                    success=False, 
                    backtrack=False, 
                    parent_id=parent_id
                )

        return None

    # ========== FIXED: These methods are now INSIDE the class ==========
    def RecursiveBacktrack(self):
        self.search_steps = 0
        self.tracker.clear()  # Reset tracker
        return self.Backtrack({})

    def ImprovedRecursiveBacktrack(self):
        self.search_steps = 0
        self.tracker.clear()  # Reset tracker
        domains = self.InitialDomains()
        return self.ImprovedBacktrack({}, domains)

    def LCVRecursiveBacktrack(self):
        self.search_steps = 0
        self.tracker.clear()  # Reset tracker
        domains = self.InitialDomains()
        return self.LCVBacktrack({}, domains)


#QUESTION D: COMPARING STRATEGIES

#Declaring the smaller instance using the first five exams
SmallerVariables = {
    "CSC711": {"students": 70, "type": "Written"},
    "CSC712": {"students": 55, "type": "Written"},
    "CSC713": {"students": 35, "type": "Computer based"},
    "CSC714": {"students": 40, "type": "Written"},
    "CSC715": {"students": 25, "type": "Computer based"}
}

#Declaring the extended instance with two additional exams
ExtendedVariables = {
    "CSC711": {"students": 70, "type": "Written"},
    "CSC712": {"students": 55, "type": "Written"},
    "CSC713": {"students": 35, "type": "Computer based"},
    "CSC714": {"students": 40, "type": "Written"},
    "CSC715": {"students": 25, "type": "Computer based"},
    "MAT701": {"students": 60, "type": "Written"},
    "STA701": {"students": 45, "type": "Written"},
    "PHY701": {"students": 30, "type": "Written"},
    "ENG701": {"students": 50, "type": "Written"},
    "CSC716": {"students": 30, "type": "Computer based"}
}

#Declaring the additional overlaps for the extended instance
ExtendedOverlappingExams = Overlapping_Exams + [
    ("ENG701", "CSC712"),
    ("ENG701", "PHY701"),
    ("CSC716", "CSC711"),
    ("CSC716", "CSC714")
]

#Keeping only overlaps involving exams in the selected instance
def GetRelevantOverlaps(variables, overlapping_exams):
    
    relevantOverlaps = []

    for first_exam, second_exam in overlapping_exams:
        if first_exam in variables and second_exam in variables:
            relevantOverlaps.append((first_exam, second_exam))

    return relevantOverlaps

#Converting a timetable solution into a table
def TimetableDF(solution):
    
    output = {
        exam: {"Time Slot": time, "Venue": venue}
        for exam, (time, venue) in solution.items()
    }

    return pd.DataFrame.from_dict(output, orient="index")


#Building a text section for each generated timetable
def BuildTimetableSection(instance_name,strategy_name,search_steps,status,timetable_df):
    
    section = []
    
    section.append("=" * 70)
    section.append(f"Instance: {instance_name}")
    section.append(f"Strategy: {strategy_name}")
    section.append(f"Status: {status}")
    section.append(f"Search steps: {search_steps}")

    if timetable_df is not None:
        section.append("")
        section.append(str(timetable_df))

    return "\n".join(section)


#Running all three strategies on one problem instance
def RunInstanceComparison(instance_name, variables, overlapping_exams):
    
    results = []
    
    timetableSections = []

    scheduler = TimetableScheduler(variables, overlapping_exams)

    fixedSolution = scheduler.RecursiveBacktrack()
    
    fixedSteps = scheduler.search_steps

    if fixedSolution is not None:
        fixedStatus = "Solved"
        fixedDf = TimetableDF(fixedSolution)

    else:
        fixedStatus = "Failed"
        fixedDf = None

    fixedStrategyName = "Backtracking"

    results.append({
        "Instance": instance_name,
        "Number of Exams": len(variables),
        "Strategy": fixedStrategyName,
        "Search Steps": fixedSteps,
        "Status": fixedStatus
    })

    timetableSections.append(
        BuildTimetableSection(
            instance_name,
            fixedStrategyName,
            fixedSteps,
            fixedStatus,
            fixedDf
        )
    )

    improvedSol = scheduler.ImprovedRecursiveBacktrack()

    improvedSteps = scheduler.search_steps

    if improvedSol is not None:
        improved_status = "Solved"
        improved_df = TimetableDF(improvedSol)
    else:
        improved_status = "Failed"
        improved_df = None

    improvedStrategyName = (
        "MRV + Degree Heuristic + Forward Checking"
    )

    results.append({
        "Instance": instance_name,
        "Number of Exams": len(variables),
        "Strategy": improvedStrategyName,
        "Search Steps": improvedSteps,
        "Status": improved_status
    })

    timetableSections.append(
        BuildTimetableSection(
            instance_name,
            improvedStrategyName,
            improvedSteps,
            improved_status,
            improved_df
        )
    )

    lcvSolution = scheduler.LCVRecursiveBacktrack()
    
    lcvSteps = scheduler.search_steps

    if lcvSolution is not None:
        lcv_status = "Solved"
        lcv_df = TimetableDF(lcvSolution)
    
    else:
        lcv_status = "Failed"
        lcv_df = None

    lcv_strategy_name = (
        "MRV + Degree Heuristic + Forward Checking + LCV"
    )

    results.append({
        "Instance": instance_name,
        "Number of Exams": len(variables),
        "Strategy": lcv_strategy_name,
        "Search Steps": lcvSteps,
        "Status": lcv_status
    })

    timetableSections.append(
        BuildTimetableSection(
            instance_name,
            lcv_strategy_name,
            lcvSteps,
            lcv_status,
            lcv_df
        )
    )

    return results, timetableSections



# QUESTION E: OVER CONSTRAINED INSTANCE

OverconstrainedTimeSlots = Time_Slots[:4]

#Running all strategies on the over constrained instance
def RunOverconstrainedComparison(variables, overlapping_exams):
    results = []

    scheduler = TimetableScheduler(
        variables,
        overlapping_exams,
        OverconstrainedTimeSlots,
        "Hall B"
    )

    fixedSolution = scheduler.RecursiveBacktrack()
    fixed_steps = scheduler.search_steps

    if fixedSolution is None:
        fixed_status = "Failure correctly reported"
   
    else:
        fixed_status = "Unexpectedly solved"

    results.append({
        "Strategy": "Backtracking",
        "Result": fixed_status,
        "Search Steps Before Failure": fixed_steps
    })

    improved_solution = scheduler.ImprovedRecursiveBacktrack()
    
    improved_steps = scheduler.search_steps

    if improved_solution is None:
        improved_status = "Failure correctly reported"
    else:
        improved_status = "Unexpectedly solved"

    results.append({
        "Strategy": "MRV + Degree Heuristic + Forward Checking",
        "Result": improved_status,
        "Search Steps Before Failure": improved_steps
    })

    lcv_solution = scheduler.LCVRecursiveBacktrack()
    lcv_steps = scheduler.search_steps

    if lcv_solution is None:
        lcv_status = "Failure correctly reported"
    else:
        lcv_status = "Unexpectedly solved"

    results.append({
        "Strategy": (
            "MRV + Degree Heuristic + Forward Checking + LCV"
        ),
        "Result": lcv_status,
        "Search Steps Before Failure": lcv_steps
    })

    return pd.DataFrame(results)


# OUTPUT GENERATION: QN B, C, D & E

if __name__ == "__main__":

    # Creating an instance of the timetable scheduler
    scheduler = TimetableScheduler()

    # QN B: CSP SOLVER IMPLEMENTATION

    print("\nQUESTION B: CSP SOLVER IMPLEMENTATION")
    print("-" * 70)

    # Running the normal backtracking solver
    solution = scheduler.RecursiveBacktrack()
    search_steps = scheduler.search_steps

    if solution:

        print("Timetable successfully generated!")
        print(f"Search steps taken: {search_steps}")

        df = TimetableDF(solution)
        print(f"\n{df}")

        # Question B requires the timetable to be written to a text file
        with open("Timetable.txt", mode="w", encoding="utf-8") as file:
            file.write(
                f"Timetable successfully generated!\n"
                f"Search steps taken: {search_steps}\n\n"
                f"{df}"
            )

        print("\nTimetable saved to Timetable.txt")

    else:

        print("Error: No valid schedule could resolve constraints.")

    # QN C: SEARCH STRATEGY COMPARISON

    print("\nQUESTION C: SEARCH STRATEGY COMPARISON")
    print("-" * 70)

    # Reusing the normal backtracking result already produced in Question B
    simple_solution = solution
    simple_search_steps = search_steps

    # Running the improved search strategy using MRV, Degree Heuristic and Forward Checking
    improved_solution = scheduler.ImprovedRecursiveBacktrack()
    improved_search_steps = scheduler.search_steps

    # Running the improved search strategy using MRV, Degree Heuristic, Forward Checking and LCV
    lcv_solution = scheduler.LCVRecursiveBacktrack()
    lcv_search_steps = scheduler.search_steps

    # Displaying the results of the simple backtracking strategy
    if simple_solution:

        print("\nBACKTRACKING")
        print("Timetable successfully generated!")
        print(f"Search steps taken: {simple_search_steps}")

        simple_df = TimetableDF(simple_solution)
        print(f"\n{simple_df}")

    else:

        print("\nError: Backtracking could not resolve constraints.")

    # Displaying the results of the improved search strategy
    if improved_solution:

        print("\nMRV + DEGREE HEURISTIC + FORWARD CHECKING")
        print("Timetable successfully generated!")
        print(f"Search steps taken: {improved_search_steps}")

        improved_df = TimetableDF(improved_solution)
        print(f"\n{improved_df}")

    else:

        print(
            "\nError: MRV + Degree Heuristic + Forward Checking "
            "could not resolve constraints."
        )

    # Displaying the results of the improved search strategy with LCV
    if lcv_solution:

        print("\nMRV + DEGREE HEURISTIC + FORWARD CHECKING + LCV")
        print("Timetable successfully generated!")
        print(f"Search steps taken: {lcv_search_steps}")

        lcv_df = TimetableDF(lcv_solution)
        print(f"\n{lcv_df}")

    else:

        print(
            "\nError: MRV + Degree Heuristic + Forward Checking + LCV "
            "could not resolve constraints."
        )

    # QN D: PERFORMANCE COMPARISON OF SEARCH STRATEGIES

    print("\nQUESTION D: PERFORMANCE COMPARISON OF SEARCH STRATEGIES")
    print("-" * 70)

    # Creating the overlap constraints for each problem instance
    smaller_overlaps = GetRelevantOverlaps(
        SmallerVariables,
        Overlapping_Exams
    )

    full_overlaps = GetRelevantOverlaps(
        Variables,
        Overlapping_Exams
    )

    extended_overlaps = GetRelevantOverlaps(
        ExtendedVariables,
        ExtendedOverlappingExams
    )

    # Defining the problem instances to be compared
    instances = [
        (
            "Smaller Instance",
            SmallerVariables,
            smaller_overlaps
        ),
        (
            "Full Shared Base Instance",
            Variables,
            full_overlaps
        ),
        (
            "Extended Instance",
            ExtendedVariables,
            extended_overlaps
        )
    ]

    # Storing the performance results from all instances
    all_results = []

    # Running all search strategies on each problem instance
    for instance in instances:

        instance_name = instance[0]
        variables = instance[1]
        overlapping_exams = instance[2]

        instance_results, timetableSections = (
            RunInstanceComparison(
                instance_name,
                variables,
                overlapping_exams
            )
        )

        all_results.extend(instance_results)

    # Displaying the performance comparison table
    results_df = pd.DataFrame(all_results)
    print(results_df.to_string(index=False))

    # QN E: OVER-CONSTRAINED PROBLEM ANALYSIS

    print("\nQUESTION E: OVER-CONSTRAINED PROBLEM ANALYSIS")
    print("-" * 70)

    # Running all search strategies on the over-constrained problem
    overconstrained_results_df = (
        RunOverconstrainedComparison(
            Variables,
            full_overlaps
        )
    )

    # Explaining why the over-constrained problem has no valid solution
    print(
        "The instance is infeasible because there are six written exams, but Hall B can host only one exam in each of the four available time slots.\n"
    )

    # Displaying the performance of each search strategy
    print(overconstrained_results_df.to_string(index=False))

    # QUESTION F: SEARCH TREE VISUALIZER

    print("\n" + "="*70)
    print("QUESTION F: SEARCH TREE VISUALIZER")
    print("="*70)

    # Create a fresh scheduler for visualization
    vis_scheduler = TimetableScheduler()

    # Run simple backtracking and capture tree
    print("\nGenerating search tree for Simple Backtracking...")
    simple_solution = vis_scheduler.RecursiveBacktrack()
    simple_nodes = vis_scheduler.tracker.nodes

    if simple_solution:
        print(f"Simple backtracking found solution in {vis_scheduler.search_steps} steps")
        print_tree_summary(simple_nodes)
        simple_tree_path = visualize_search_tree(simple_nodes, "Simple Backtracking", "simple_search_tree")
        print(f"Simple tree saved to: {simple_tree_path}")

    # Run improved strategy and capture tree
    print("\nGenerating search tree for Improved Strategy (MRV + Degree + FC)...")
    vis_scheduler.tracker.clear()
    improved_solution = vis_scheduler.ImprovedRecursiveBacktrack()
    improved_nodes = vis_scheduler.tracker.nodes

    if improved_solution:
        print(f"Improved strategy found solution in {vis_scheduler.search_steps} steps")
        print_tree_summary(improved_nodes)
        improved_tree_path = visualize_search_tree(improved_nodes, "Improved Strategy", "improved_search_tree")
        print(f"Improved tree saved to: {improved_tree_path}")

    # Run LCV strategy and capture tree
    print("\nGenerating search tree for LCV Strategy...")
    vis_scheduler.tracker.clear()
    lcv_solution = vis_scheduler.LCVRecursiveBacktrack()
    lcv_nodes = vis_scheduler.tracker.nodes

    if lcv_solution:
        print(f"LCV strategy found solution in {vis_scheduler.search_steps} steps")
        print_tree_summary(lcv_nodes)
        lcv_tree_path = visualize_search_tree(lcv_nodes, "LCV Strategy", "lcv_search_tree")
        print(f"LCV tree saved to: {lcv_tree_path}")

    print("\n" + "="*70)
    print("Search tree visualizations complete!")
    print("Check the generated PNG files:")
    print("  - simple_search_tree.png")
    print("  - improved_search_tree.png") 
    print("  - lcv_search_tree.png")
    print("="*70)