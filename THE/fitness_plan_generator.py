"""
Dynamic Fitness Plan Generator
This replaces the massive JSON file with intelligent plan generation
"""

class FitnessPlanGenerator:
    
    # Base calorie requirements (for 50kg baseline)
    BASE_CALORIES = {
        'weight_gain': {'beginner': 1800, 'intermediate': 2100, 'advanced': 2400},
        'lose_fat': {'beginner': 1300, 'intermediate': 1500, 'advanced': 1600},
        'general_fitness': {'beginner': 1600, 'intermediate': 1800, 'advanced': 2000}
    }
    
    # Calorie adjustment per kg
    CALORIE_PER_KG = {
        'weight_gain': 25,
        'lose_fat': 15,
        'general_fitness': 20
    }
    
    # Macro ratios
    MACROS = {
        'weight_gain': {'beginner': {'protein': 25, 'carbs': 48, 'fats': 27},
                       'intermediate': {'protein': 28, 'carbs': 42, 'fats': 30},
                       'advanced': {'protein': 32, 'carbs': 38, 'fats': 30}},
        'lose_fat': {'beginner': {'protein': 32, 'carbs': 38, 'fats': 30},
                    'intermediate': {'protein': 38, 'carbs': 32, 'fats': 30},
                    'advanced': {'protein': 42, 'carbs': 28, 'fats': 30}},
        'general_fitness': {'beginner': {'protein': 27, 'carbs': 43, 'fats': 30},
                           'intermediate': {'protein': 30, 'carbs': 40, 'fats': 30},
                           'advanced': {'protein': 33, 'carbs': 37, 'fats': 30}}
    }
    
    # Food database by goal type
    FOODS = {
        'weight_gain': {
            'indian': [
                "Paneer butter masala with naan",
                "Chicken curry with rice",
                "Rajma chawal with ghee",
                "Aloo paratha with butter and curd",
                "Mutton biryani with raita",
                "Egg bhurji with paratha",
                "Chole bhature",
                "Keema with butter naan",
                "Sweet lassi with almonds",
                "Masala dosa with potato filling",
                "Prawn curry with rice",
                "Palak paneer with roti"
            ],
            'western': [
                "Chicken pasta with cream sauce",
                "Beef burger with fries",
                "Protein pancakes with syrup",
                "Tuna sandwich with mayo",
                "Ribeye steak with potatoes",
                "Mass gainer smoothie",
                "Peanut butter and jelly sandwich",
                "Salmon with quinoa",
                "Turkey and cheese wrap",
                "Greek yogurt with granola and honey",
                "Protein shake with whole milk",
                "Chicken alfredo"
            ]
        },
        'lose_fat': {
            'indian': [
                "Grilled tandoori chicken",
                "Moong dal (no oil)",
                "Vegetable curry (minimal oil)",
                "Roti without butter",
                "Sprouts salad with lemon",
                "Steamed idli with sambhar",
                "Grilled fish tikka",
                "Egg white bhurji",
                "Low-fat paneer tikka",
                "Vegetable khichdi",
                "Cucumber raita",
                "Palak (spinach) curry"
            ],
            'western': [
                "Grilled chicken breast with greens",
                "Egg white omelette",
                "Tuna salad (no mayo)",
                "Turkey breast slices",
                "Baked cod with vegetables",
                "Protein shake with water",
                "Green salad with olive oil",
                "Boiled eggs",
                "Vegetable soup",
                "Grilled salmon with asparagus",
                "Low-fat Greek yogurt",
                "Chicken salad with light dressing"
            ]
        },
        'general_fitness': {
            'indian': [
                "Dal tadka with rice",
                "Paneer do pyaza with roti",
                "Chicken curry (moderate oil)",
                "Mixed vegetable sabzi",
                "Egg curry with rice",
                "Curd rice with pickle",
                "Idli with sambhar and chutney",
                "Vegetable khichdi",
                "Simple fish curry",
                "Chapati with rajma",
                "Upma with vegetables",
                "Moong dal cheela"
            ],
            'western': [
                "Grilled chicken with rice",
                "Pasta with marinara sauce",
                "Turkey sandwich",
                "Oatmeal with fruits",
                "Fish with roasted vegetables",
                "Greek yogurt with granola",
                "Chicken breast with sweet potato",
                "Quinoa bowl with vegetables",
                "Salmon with brown rice",
                "Egg and vegetable scramble",
                "Protein smoothie bowl",
                "Turkey wrap with vegetables"
            ]
        }
    }
    
    # Workout templates
    WORKOUT_TEMPLATES = {
        'weight_gain': {
            'beginner': {
                'frequency': '3-4 days/week',
                'exercises': [
                    'Goblet squats (3x10)',
                    'Push-ups (3x10)',
                    'Dumbbell rows (3x10)',
                    'Overhead press (3x8)',
                    'Lunges (3x10 each leg)',
                    'Plank holds (3x30sec)'
                ],
                'rest': '90-120 seconds',
                'duration': '30-40 min'
            },
            'intermediate': {
                'frequency': '4-5 days/week',
                'exercises': [
                    'Barbell bench press (4x8)',
                    'Barbell squats (4x8)',
                    'Barbell rows (4x10)',
                    'Overhead press (4x8)',
                    'Romanian deadlifts (3x10)',
                    'Pull-ups (3x8)',
                    'Dips (3x10)',
                    'Bicep curls (3x12)',
                    'Tricep extensions (3x12)'
                ],
                'rest': '90-120 seconds',
                'duration': '50-60 min'
            },
            'advanced': {
                'frequency': '5-6 days/week',
                'exercises': [
                    'Heavy bench press (5x5)',
                    'Heavy squats (5x5)',
                    'Deadlifts (5x3)',
                    'Weighted pull-ups (4x6)',
                    'Barbell rows (5x5)',
                    'Overhead press (4x6)',
                    'Front squats (4x6)',
                    'Incline press (4x8)',
                    'Romanian deadlifts (4x8)',
                    'Dips (weighted, 3x8)',
                    'Olympic lift variations'
                ],
                'rest': '2-3 minutes for heavy compounds',
                'duration': '60-75 min'
            }
        },
        'lose_fat': {
            'beginner': {
                'frequency': '3-4 days/week',
                'exercises': [
                    'Brisk walking (20-30 min)',
                    'Bodyweight squats (3x12)',
                    'Modified push-ups (3x8)',
                    'Plank holds (3x20sec)',
                    'Lunges (3x10 each)',
                    'Light cycling (15-20 min)'
                ],
                'rest': '60-75 seconds',
                'duration': '25-35 min'
            },
            'intermediate': {
                'frequency': '4-5 days/week',
                'exercises': [
                    'HIIT intervals (20-30 min)',
                    'Push-ups (4x12)',
                    'Squats (4x15)',
                    'Burpees (3x10)',
                    'Mountain climbers (3x20)',
                    'Jumping jacks (3x20)',
                    'Dumbbell rows (4x10)',
                    'Bicycle crunches (3x20)',
                    'Jump rope (5 min intervals)'
                ],
                'rest': '45-60 seconds',
                'duration': '40-50 min'
            },
            'advanced': {
                'frequency': '5-6 days/week',
                'exercises': [
                    'Fasted cardio (30 min)',
                    'HIIT sprints (20 min)',
                    'Heavy compound lifts (maintain muscle)',
                    'Metabolic circuits',
                    'Battle ropes (5 rounds)',
                    'Box jumps (4x10)',
                    'Burpees (5x15)',
                    'Rowing machine intervals',
                    'Assault bike sprints',
                    'Full body conditioning'
                ],
                'rest': '30-45 seconds for conditioning',
                'duration': '50-70 min'
            }
        },
        'general_fitness': {
            'beginner': {
                'frequency': '3-4 days/week',
                'exercises': [
                    'Full body circuit training',
                    'Squats (3x12)',
                    'Push-ups (3x10)',
                    'Rows (3x10)',
                    'Walking/light jogging (20 min)',
                    'Yoga or stretching',
                    'Plank holds (3x30sec)'
                ],
                'rest': '60-90 seconds',
                'duration': '30-40 min'
            },
            'intermediate': {
                'frequency': '4-5 days/week',
                'exercises': [
                    'Upper body strength day',
                    'Lower body strength day',
                    'Cardio intervals (30 min)',
                    'Core and flexibility work',
                    'Mixed compound movements',
                    'Functional training',
                    'Sports or recreational activity'
                ],
                'rest': '75-90 seconds',
                'duration': '45-55 min'
            },
            'advanced': {
                'frequency': '5-6 days/week',
                'exercises': [
                    'Heavy compound lifts (periodized)',
                    'Cardiovascular performance training',
                    'Power and explosiveness work',
                    'Hypertrophy blocks',
                    'Functional athletic training',
                    'Sport-specific conditioning',
                    'Advanced mobility work'
                ],
                'rest': 'Varies by training block',
                'duration': '55-70 min'
            }
        }
    }
    
    @staticmethod
    def get_weight_category(weight, height):
        """Determine weight/height category"""
        if weight <= 50:
            if height <= 165:
                return "40-50kg_150-165cm"
            else:
                return "40-50kg_165-175cm"
        elif weight <= 60:
            if height <= 170:
                return "50-60kg_155-170cm"
            else:
                return "50-60kg_170-180cm"
        elif weight <= 70:
            if height <= 175:
                return "60-70kg_160-175cm"
            else:
                return "60-70kg_175-185cm"
        elif weight <= 80:
            if height <= 180:
                return "70-80kg_165-180cm"
            else:
                return "70-80kg_180-190cm"
        elif weight <= 90:
            if height <= 185:
                return "80-90kg_170-185cm"
            else:
                return "80-90kg_185-195cm"
        elif weight <= 100:
            if height <= 190:
                return "90-100kg_175-190cm"
            else:
                return "90-100kg_190-200cm"
        elif weight <= 110:
            if height <= 195:
                return "100-110kg_180-195cm"
            else:
                return "100-110kg_195-205cm"
        else:
            if height <= 200:
                return "110-120kg_185-200cm"
            else:
                return "110-120kg_200-210cm"
    
    @classmethod
    def generate_diet_plan(cls, weight, height, goal, intensity):
        """Generate personalized diet plan"""
        
        # Calculate calories based on weight
        base_cal = cls.BASE_CALORIES[goal][intensity]
        cal_adjustment = (weight - 50) * cls.CALORIE_PER_KG[goal]
        total_calories = base_cal + cal_adjustment
        
        # Get macros
        macros = cls.MACROS[goal][intensity]
        
        # Adjust intensity descriptions
        intensity_desc = {
            'beginner': 'gentle introduction' if goal == 'weight_gain' else 'sustainable start',
            'intermediate': 'structured progression' if goal == 'weight_gain' else 'moderate intensity',
            'advanced': 'optimized performance' if goal == 'weight_gain' else 'aggressive protocol'
        }
        
        # Select foods (randomize or use all)
        indian_foods = cls.FOODS[goal]['indian'][:6]
        western_foods = cls.FOODS[goal]['western'][:6]
        
        # Calculate meal distribution
        meal_cal = total_calories / 6  # 6 meals
        
        diet_plan = {
            'overview': f"{intensity_desc[intensity].capitalize()} with focus on {goal.replace('_', ' ')}. Suitable for {weight}kg individual.",
            'calorie_target': f"{int(total_calories - 100)}-{int(total_calories + 100)} calories/day",
            'macros': f"Protein: {macros['protein']}%, Carbs: {macros['carbs']}%, Fats: {macros['fats']}%",
            'indian_foods': indian_foods,
            'western_foods': western_foods,
            'meal_schedule': [
                f"Breakfast (7-8 AM): High-protein meal ({int(meal_cal * 1.2)} cal)",
                f"Mid-morning (10-11 AM): Snack ({int(meal_cal * 0.7)} cal)",
                f"Lunch (1-2 PM): Main meal ({int(meal_cal * 1.3)} cal)",
                f"Pre-workout (4-5 PM): Light fuel ({int(meal_cal * 0.6)} cal)",
                f"Dinner (7-8 PM): Protein-focused ({int(meal_cal * 1.2)} cal)",
                f"Evening (9-10 PM): Light snack ({int(meal_cal * 0.5)} cal)"
            ],
            'hydration': f"{round(weight * 0.035, 1)} liters water daily",
            'supplements': cls._get_supplements(goal, intensity)
        }
        
        return diet_plan
    
    @classmethod
    def generate_workout_plan(cls, weight, height, goal, intensity):
        """Generate personalized workout plan"""
        
        template = cls.WORKOUT_TEMPLATES[goal][intensity]
        
        # Adjust based on weight (heavier = more rest, careful progression)
        rest_adjustment = ""
        if weight > 90:
            rest_adjustment = " (Add 15-30 sec rest for heavier loads)"
        
        workout_plan = {
            'overview': f"{intensity.capitalize()} {goal.replace('_', ' ')} program for {weight}kg individual",
            'frequency': template['frequency'],
            'weekly_schedule': cls._generate_weekly_schedule(goal, intensity, template['exercises']),
            'progression': cls._get_progression_guide(intensity, weight),
            'rest_between_sets': template['rest'] + rest_adjustment,
            'warm_up': f"{5 if intensity == 'beginner' else 8 if intensity == 'intermediate' else 10} minutes dynamic warm-up",
            'cool_down': f"{5 if intensity == 'beginner' else 8 if intensity == 'intermediate' else 10} minutes stretching"
        }
        
        return workout_plan
    
    @staticmethod
    def _generate_weekly_schedule(goal, intensity, exercises):
        """Generate weekly workout schedule"""
        
        schedules = {
            'beginner': [
                f"Monday: Full body - {', '.join(exercises[:4])} (30 min)",
                "Tuesday: Rest or light walking (20 min)",
                f"Wednesday: Full body - {', '.join(exercises[2:])} (30 min)",
                "Thursday: Rest",
                f"Friday: Full body - All exercises (35 min)",
                "Saturday: Optional light activity (20 min)",
                "Sunday: Complete rest"
            ],
            'intermediate': [
                f"Monday: Upper body - {', '.join(exercises[:4])} (45 min)",
                f"Tuesday: Lower body - {', '.join(exercises[4:])} (45 min)",
                "Wednesday: Rest or light cardio (20 min)",
                f"Thursday: Push focus - {', '.join(exercises[:3])} (40 min)",
                f"Friday: Pull focus - {', '.join(exercises[3:6])} (40 min)",
                "Saturday: Active recovery or core (30 min)",
                "Sunday: Rest"
            ],
            'advanced': [
                f"Monday: Heavy push - {', '.join(exercises[:3])} (60 min)",
                f"Tuesday: Heavy pull - {', '.join(exercises[3:6])} (60 min)",
                f"Wednesday: Legs - {', '.join(exercises[6:])} (65 min)",
                f"Thursday: Upper hypertrophy - Volume work (55 min)",
                f"Friday: Lower hypertrophy - Volume work (55 min)",
                "Saturday: Conditioning or sport activity (45 min)",
                "Sunday: Active recovery or rest"
            ]
        }
        
        return schedules.get(intensity, schedules['beginner'])
    
    @staticmethod
    def _get_progression_guide(intensity, weight):
        """Get progression guidelines"""
        
        guides = {
            'beginner': f"Add 2-3 reps per week. Increase weight by 2.5kg when all reps completed easily.",
            'intermediate': f"Progressive overload: add weight when completing all sets with 2 reps in reserve. Deload every 4 weeks.",
            'advanced': f"Periodized progression with 4-week blocks. Track all lifts. Deload week 5. Adjust for body weight {weight}kg."
        }
        
        return guides.get(intensity, guides['beginner'])
    
    @staticmethod
    def _get_supplements(goal, intensity):
        """Recommend supplements based on goal and intensity"""
        
        supplements = {
            'weight_gain': {
                'beginner': "Optional: Whey protein, Multivitamin",
                'intermediate': "Recommended: Whey protein, Creatine, Multivitamin, Omega-3",
                'advanced': "Advanced: Whey protein, Creatine, BCAAs, Pre-workout, Multivitamin"
            },
            'lose_fat': {
                'beginner': "Optional: Multivitamin, Green tea",
                'intermediate': "Recommended: Whey protein, BCAAs, Multivitamin",
                'advanced': "Advanced: Whey, Casein, BCAAs, L-Carnitine, Thermogenic, Multivitamin"
            },
            'general_fitness': {
                'beginner': "Optional: Basic multivitamin",
                'intermediate': "Recommended: Protein powder, Multivitamin, Omega-3",
                'advanced': "Advanced: Whey, Creatine, BCAAs, Pre-workout, Multivitamin, Omega-3"
            }
        }
        
        return supplements[goal][intensity]


# ===== USAGE EXAMPLE =====
if __name__ == "__main__":
    
    generator = FitnessPlanGenerator()
    
    # Example 1: 65kg person wanting weight gain (beginner)
    weight, height = 65, 170
    goal = 'weight_gain'
    intensity = 'beginner'
    
    diet = generator.generate_diet_plan(weight, height, goal, intensity)
    workout = generator.generate_workout_plan(weight, height, goal, intensity)
    
    print("=== DIET PLAN ===")
    print(f"Calories: {diet['calorie_target']}")
    print(f"Macros: {diet['macros']}")
    print(f"Indian foods: {diet['indian_foods'][:3]}")
    
    print("\n=== WORKOUT PLAN ===")
    print(f"Frequency: {workout['frequency']}")
    print(f"Schedule: {workout['weekly_schedule'][0]}")