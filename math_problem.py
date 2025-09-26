import random


class MathProblem:
    def __init__(self, problem_type, difficulty=1):
        self.type = problem_type
        self.difficulty = difficulty
        self.a, self.b, self.correct_result = self.generate_problem()
        self.text = self.get_problem_text()
        self.wrong_result = self.generate_wrong_answer()

    def generate_problem(self):
        if self.type == "addition":
            a = random.randint(1, 5 + self.difficulty * 3)
            b = random.randint(1, 5 + self.difficulty * 3)
            return a, b, a + b

        elif self.type == "subtraction":
            a = random.randint(5 + self.difficulty * 3, 10 + self.difficulty * 5)
            b = random.randint(1, a - 1)
            return a, b, a - b

        elif self.type == "multiplication":
            a = random.randint(1, 3 + self.difficulty)
            b = random.randint(1, 5 + self.difficulty)
            return a, b, a * b

        elif self.type == "division":
            b = random.randint(1, 3 + self.difficulty)
            result = random.randint(1, 5 + self.difficulty)
            a = b * result
            return a, b, result

    def generate_wrong_answer(self):
        while True:
            wrong_result = self.correct_result + random.choice(
                [-1, 1]
            ) * random.randint(1, 5)
            if wrong_result != self.correct_result and wrong_result > 0:
                return wrong_result

    def get_problem_text(self):
        if self.type == "addition":
            return f"{self.a} + {self.b}"
        elif self.type == "subtraction":
            return f"{self.a} - {self.b}"
        elif self.type == "multiplication":
            return f"{self.a} × {self.b}"
        elif self.type == "division":
            return f"{self.a} / {self.b}"
