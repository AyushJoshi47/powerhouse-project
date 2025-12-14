import json
import math

def load_fitness_data(filename='powerhouse.json'):
    """Load fitness data from JSON file"""
    try:
        with open(filename, 'r') as file:
            return json.load(file)
    except FileNotFoundError:
        print(f"Error: {filename} not found. Please ensure the file is in the same directory.")
        return None
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON format in {filename}")
        return None

def find_matching_category(weight, height, fitness_data):
    """Find the exact matching category based on weight and height"""
    categories = fitness_data['fitness_plans']
    
    for category_key, category_data in categories.items():
        # Extract weight and height ranges
        weight_range = category_data['category_info']['weight_range']
        height_range = category_data['category_info']['height_range']
        
        # Parse ranges (format: "XX-YY kg" and "XXX-YYY cm")
        weight_min, weight_max = map(int, weight_range.split()[0].split('-'))
        height_min, height_max = map(int, height_range.split()[0].split('-'))
        
        # Check if user fits in this category
        if weight_min <= weight <= weight_max and height_min <= height <= height_max:
            return category_key, category_data
    
    # If no exact match, find closest category
    best_match = None
    min_distance = float('inf')
    
    for category_key, category_data in categories.items():
        weight_range = category_data['category_info']['weight_range']
        height_range = category_data['category_info']['height_range']
        
        weight_min, weight_max = map(int, weight_range.split()[0].split('-'))
        height_min, height_max = map(int, height_range.split()[0].split('-'))
        
        # Calculate distance from category center
        weight_center = (weight_min + weight_max) / 2
        height_center = (height_min + height_max) / 2
        distance = math.sqrt((weight - weight_center)**2 + (height - height_center)**2)
        
        if distance < min_distance:
            min_distance = distance
            best_match = (category_key, category_data)
    
    return best_match

def get_user_input():
    """Get user weight, height, and goal"""
    print("=" * 50)
    print("PERSONALIZED FITNESS PLANNER")
    print("=" * 50)
    
    # Get weight
    while True:
        try:
            weight = float(input("\nEnter your weight (kg): "))
            if 30 <= weight <= 150:
                break
            else:
                print("Please enter weight between 30-150 kg")
        except ValueError:
            print("Please enter a valid number")
    
    # Get height
    while True:
        try:
            height = float(input("Enter your height (cm): "))
            if 140 <= height <= 210:
                break
            else:
                print("Please enter height between 140-210 cm")
        except ValueError:
            print("Please enter a valid number")
    
    # Get goal
    print("\nSelect your fitness goal:")
    print("1. Weight Gain")
    print("2. Lose Fat") 
    print("3. General Fitness")
    
    while True:
        try:
            choice = int(input("\nEnter your choice (1-3): "))
            if choice == 1:
                goal = "weight_gain"
                goal_name = "Weight Gain"
                break
            elif choice == 2:
                goal = "lose_fat"
                goal_name = "Lose Fat"
                break
            elif choice == 3:
                goal = "general_fitness"
                goal_name = "General Fitness"
                break
            else:
                print("Please enter 1, 2, or 3")
        except ValueError:
            print("Please enter a valid number")
    
    return weight, height, goal, goal_name

def display_plan_data(category_data, goal, goal_name, weight, height):
    """Display the exact data from JSON file in a clean format"""
    
    # Get the specific plan data
    plan_data = category_data[goal]
    diet_plan = plan_data['diet_plan']
    workout_plan = plan_data['workout_plan']
    category_info = category_data['category_info']
    
    print("\n" + "=" * 60)
    print(f"FITNESS PLAN FOR {goal_name.upper()}")
    print("=" * 60)
    
    # Category Information
    print(f"\nYOUR CATEGORY MATCH:")
    print(f"Weight Range: {category_info['weight_range']}")
    print(f"Height Range: {category_info['height_range']}")
    print(f"Demographics: {category_info['typical_demographics']}")
    print(f"BMR Estimate: {category_info['bmr_estimate']}")
    
    # Diet Plan Section
    print(f"\nDIET PLAN")
    print("-" * 40)
    print(f"Overview: {diet_plan['overview']}")
    print(f"Daily Calories: {diet_plan['calorie_target']}")
    print(f"Macronutrients: {diet_plan['macros']}")
    
    print(f"\nFOODS TO EAT:")
    for i, food in enumerate(diet_plan['foods_to_eat'], 1):
        print(f"  {i}. {food}")
    
    print(f"\nFOODS TO LIMIT:")
    for i, food in enumerate(diet_plan['foods_to_limit'], 1):
        print(f"  {i}. {food}")
    
    print(f"\nDAILY MEAL SCHEDULE:")
    for i, meal in enumerate(diet_plan['meal_schedule'], 1):
        print(f"  {i}. {meal}")
    
    # Workout Plan Section
    print(f"\nWORKOUT PLAN")
    print("-" * 40)
    print(f"Overview: {workout_plan['overview']}")
    print(f"Frequency: {workout_plan['frequency']}")
    
    # Display additional workout info if available
    if 'intensity' in workout_plan:
        print(f"Intensity: {workout_plan['intensity']}")
    if 'progression' in workout_plan:
        print(f"Progression: {workout_plan['progression']}")
    if 'rest_periods' in workout_plan:
        print(f"Rest Periods: {workout_plan['rest_periods']}")
    
    print(f"\nWEEKLY SCHEDULE:")
    for i, day in enumerate(workout_plan['weekly_schedule'], 1):
        print(f"  {i}. {day}")

def display_general_guidelines(fitness_data):
    """Display general guidelines from JSON"""
    guidelines = fitness_data['general_guidelines']
    
    print(f"\nGENERAL GUIDELINES")
    print("-" * 40)
    
    print(f"\nNUTRITION PRINCIPLES:")
    for i, principle in enumerate(guidelines['nutrition_principles'], 1):
        print(f"  {i}. {principle}")
    
    print(f"\nEXERCISE PRINCIPLES:")
    for i, principle in enumerate(guidelines['exercise_principles'], 1):
        print(f"  {i}. {principle}")
    
    print(f"\nSAFETY CONSIDERATIONS:")
    for i, consideration in enumerate(guidelines['safety_considerations'], 1):
        print(f"  {i}. {consideration}")

def create_goal_plan(category_data, goal, goal_name, weight, height, custom_goal_name, duration_days):
    """Create a goal plan file with auto-deletion"""
    import os
    import threading
    import time
    from datetime import datetime, timedelta
    
    filename = f"{custom_goal_name.replace(' ', '_').lower()}_plan.txt"
    
    try:
        with open(filename, 'w') as f:
            plan_data = category_data[goal]
            diet_plan = plan_data['diet_plan']
            workout_plan = plan_data['workout_plan']
            category_info = category_data['category_info']
            
            # Calculate end date
            start_date = datetime.now()
            end_date = start_date + timedelta(days=duration_days)
            
            f.write("MY PERSONAL FITNESS GOAL\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Goal Name: {custom_goal_name}\n")
            f.write(f"Start Date: {start_date.strftime('%B %d, %Y')}\n")
            f.write(f"Target End Date: {end_date.strftime('%B %d, %Y')}\n")
            f.write(f"Duration: {duration_days} days\n")
            f.write(f"Your Stats: {weight} kg, {height} cm\n")
            f.write(f"Fitness Category: {goal_name}\n\n")
            
            f.write("CATEGORY MATCH:\n")
            f.write(f"Weight Range: {category_info['weight_range']}\n")
            f.write(f"Height Range: {category_info['height_range']}\n")
            f.write(f"Demographics: {category_info['typical_demographics']}\n")
            f.write(f"BMR Estimate: {category_info['bmr_estimate']}\n\n")
            
            f.write("MY DIET PLAN:\n")
            f.write("-" * 20 + "\n")
            f.write(f"Overview: {diet_plan['overview']}\n")
            f.write(f"Daily Calories: {diet_plan['calorie_target']}\n")
            f.write(f"Macronutrients: {diet_plan['macros']}\n\n")
            
            f.write("Foods I Should Eat:\n")
            for food in diet_plan['foods_to_eat']:
                f.write(f"- {food}\n")
            
            f.write("\nFoods I Should Limit:\n")
            for food in diet_plan['foods_to_limit']:
                f.write(f"- {food}\n")
            
            f.write("\nMy Daily Meal Schedule:\n")
            for meal in diet_plan['meal_schedule']:
                f.write(f"- {meal}\n")
            
            f.write("\nMY WORKOUT PLAN:\n")
            f.write("-" * 20 + "\n")
            f.write(f"Overview: {workout_plan['overview']}\n")
            f.write(f"Frequency: {workout_plan['frequency']}\n")
            
            if 'intensity' in workout_plan:
                f.write(f"Intensity: {workout_plan['intensity']}\n")
            if 'progression' in workout_plan:
                f.write(f"Progression: {workout_plan['progression']}\n")
            if 'rest_periods' in workout_plan:
                f.write(f"Rest Periods: {workout_plan['rest_periods']}\n")
            
            f.write("\nMy Weekly Schedule:\n")
            for day in workout_plan['weekly_schedule']:
                f.write(f"- {day}\n")
            
            f.write(f"\n" + "=" * 50 + "\n")
            f.write("MOTIVATION REMINDERS:\n")
            f.write(f"- I am committed to achieving: {custom_goal_name}\n")
            f.write(f"- My goal duration is {duration_days} days\n")
            f.write("- Consistency is the key to success\n")
            f.write("- Small daily improvements lead to big results\n")
            f.write("- I will track my progress and stay motivated\n")
        
        print(f"\nGoal plan created successfully: {filename}")
        
        # Schedule file deletion
        def delete_file():
            time.sleep(duration_days * 24 * 3600)  # Convert days to seconds
            try:
                if os.path.exists(filename):
                    os.remove(filename)
                    print(f"\nGoal completed! {filename} has been automatically deleted.")
            except Exception as e:
                print(f"Error deleting file: {e}")
        
        # Start deletion timer in background
        deletion_thread = threading.Thread(target=delete_file, daemon=True)
        deletion_thread.start()
        
        print(f"File will be automatically deleted after {duration_days} days.")
        
    except Exception as e:
        print(f"Error creating goal plan: {e}")

def get_goal_commitment():
    """Ask user about following the plan and get goal details"""
    print("\n" + "=" * 60)
    
    while True:
        follow_plan = input("Do you want to follow this plan? (y/n): ").lower().strip()
        if follow_plan in ['y', 'yes', 'n', 'no']:
            break
        print("Please enter 'y' for yes or 'n' for no")
    
    if follow_plan in ['n', 'no']:
        return None, None
    
    # Get custom goal name
    while True:
        custom_goal_name = input("\nWhat would you like to name your goal? ").strip()
        if len(custom_goal_name) >= 3:
            break
        print("Please enter a goal name with at least 3 characters")
    
    # Get duration
    while True:
        try:
            duration = int(input("For how many days do you want to follow this plan? "))
            if 7 <= duration <= 365:
                break
            else:
                print("Please enter a duration between 7-365 days")
        except ValueError:
            print("Please enter a valid number of days")
    
    return custom_goal_name, duration

def main():
    """Main program function"""
    # Load the fitness data from JSON file
    fitness_data = load_fitness_data()
    if not fitness_data:
        return
    
    # Get user input
    weight, height, goal, goal_name = get_user_input()
    
    # Find matching category
    category_key, category_data = find_matching_category(weight, height, fitness_data)
    
    if not category_data:
        print("No matching category found in the data.")
        return
    
    # Check if the goal exists in the category
    if goal not in category_data:
        print(f"Goal '{goal_name}' not found in the selected category.")
        return
    
    # Display the plan data from JSON
    display_plan_data(category_data, goal, goal_name, weight, height)
    
    # Display general guidelines
    display_general_guidelines(fitness_data)
    
    # Ask about following the plan
    custom_goal_name, duration = get_goal_commitment()
    
    if custom_goal_name and duration:
        create_goal_plan(category_data, goal, goal_name, weight, height, custom_goal_name, duration)
        print(f"\nGreat! Your goal '{custom_goal_name}' is now active for {duration} days.")
        print("Stay committed and track your progress daily!")
    else:
        print("\nNo problem! You can always come back when you're ready to commit.")
    
    print("\nThank you for using the Fitness Planner!")

if __name__ == "__main__":
    main()