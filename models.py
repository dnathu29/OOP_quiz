import json
import random

class Question:
    """Represents a single quiz question, its options, and the user's answer/score."""
    def __init__(self, data):
        self.question = data["question"]
        self.choices = data["choices"]
        self.correct = set(data["correct"]) # Use set for efficient comparison
        self.mode = data["mode"] # 'single' or 'multiple'
        self.tags = data["tags"]
        self.user_answer = set() # Stores the user's selected answers (set of strings)
        self.score = 0.0
        self.is_corrected = False

    def update_user_answer(self, answers):
        """Updates the user's answer based on the input type."""
        if self.mode == 'single' and isinstance(answers, str):
            self.user_answer = {answers}
        elif isinstance(answers, list) or isinstance(answers, set):
            self.user_answer = set(answers)
        else:
            self.user_answer = set()

    def calculate_score(self):
        """
        Calculates the score based on the strict formula required by the assignment.
        Score = max(0, (|correct ∩ selected|/|correct|) - (|selected - correct|/|correct|))
        """
        user_set = self.user_answer
        correct_set = self.correct
        
        if self.mode == 'single':
            self.score = 1.0 if user_set == correct_set else 0.0
        
        elif self.mode == 'multiple':
            total_correct = len(correct_set)
            
            # Prevent division by zero
            if total_correct == 0:
                self.score = 0.0
                return 0.0

            correctly_selected = len(correct_set.intersection(user_set))
            incorrectly_selected = len(user_set.difference(correct_set))
            ratio = (correctly_selected / total_correct) - (incorrectly_selected / total_correct)
            
            self.score = round(max(0.0, ratio), 2)
            
        return self.score


class QuestionDataset:
    """Singleton class to load quiz questions from a JSON file."""
    _instance = None

    def __new__(cls, file_path="quiz_dataset.json"):
        """ Implements the Singleton pattern: returns the existing instance if available"""
        if cls._instance is None:
            cls._instance = super(QuestionDataset, cls).__new__(cls)
            cls._instance.file_path = file_path
            cls._instance._load_data()
        return cls._instance

    def _load_data(self):
        """Loads data from the JSON file and creates question objects."""
        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.questions = [Question(q_data) for q_data in data]
        except FileNotFoundError:
            self.questions = []
            print(f"Error: File not found at {self.file_path}")
        except json.JSONDecodeError:
            self.questions = []
            print(f"Error: Invalid JSON format in {self.file_path}")

    def get_all_tags(self):
        """Returns a sorted list of all unique tags."""
        tags = set()
        for question in self.questions:
            tags.update(question.tags)
        return sorted(list(tags))

    def get_all_questions(self):
        """Returns the list of all question objects."""
        return self.questions


class QuizGenerator:
    """Generates a quiz from a dataset filtered by fields/tags."""
    def __init__(self, dataset):
        self.dataset = dataset

    def generate_quiz(self, fields, num_questions):
        """
        Generates a quiz (list of question objects) by filtering and non-replacement sampling.
        Ensures the number of sampled questions does not exceed available questions.
        """
        if not fields:
            eligible_questions = self.dataset.get_all_questions()
        else:
            eligible_questions = [
                q for q in self.dataset.get_all_questions() 
                if any(tag in fields for tag in q.tags)
            ]

        # Use min() to ensure do not sample more questions than are available
        num_to_select = min(num_questions, len(eligible_questions))
        
        if num_to_select == 0:
            return [] # Return empty list if no questions are eligible

        # non-replacement sampling
        quiz_data = random.sample(eligible_questions, num_to_select)
        # reset user answers
        quiz_questions = [Question(q.__dict__) for q in quiz_data]
        
        for q in quiz_questions:
            random.shuffle(q.choices)

        return quiz_questions

class QuizCorrector:
    """Corrects a quiz and calculates scores."""
    def __init__(self):
        pass

    def correct_quiz(self, quiz_questions):
        """Corrects all questions and returns the total score."""
        total_score = 0.0
        for question in quiz_questions:
            total_score += question.calculate_score()
            question.is_corrected = True
            
        return total_score