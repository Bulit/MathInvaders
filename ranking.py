import json
import os


class Ranking:
    def __init__(self):
        self.scores = []
        self.load()

    def load(self):
        try:
            if os.path.exists("ranking.json"):
                with open("ranking.json", "r") as f:
                    self.scores = json.load(f)
        except:
            self.scores = []

    def save(self):
        with open("ranking.json", "w") as f:
            json.dump(self.scores, f)

    def add_score(self, player_name, score):
        self.scores.append({"name": player_name, "score": score})
        self.scores.sort(key=lambda x: x["score"], reverse=True)
        self.scores = self.scores[:10]
        self.save()

    def get_top_scores(self, limit=10):
        return self.scores[:limit]
