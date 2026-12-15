"""AI MCQ Distractor Generator - pure stdlib demo."""
import difflib, random, re
from dataclasses import dataclass

BANK = {
 "planet": ["Mercury","Venus","Earth","Mars","Jupiter","Saturn","Uranus","Neptune"],
 "capital": ["New Delhi","Mumbai","Kolkata","Chennai","Jaipur","Lucknow","Patna","Bhopal"],
 "language": ["Python","Java","C++","JavaScript","Ruby","Go","Rust","Swift"],
 "gas": ["Oxygen","Nitrogen","Carbon dioxide","Hydrogen","Helium","Argon","Methane"],
 "inventor": ["Thomas Edison","Alexander Graham Bell","Nikola Tesla",
              "Albert Einstein","Isaac Newton","Marie Curie"],
}

@dataclass
class Question:
    prompt: str
    correct: str
    options: list
    answer_index: int
    difficulty: str

def similarity(a, b):
    return difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()

class DistractorGenerator:
    def __init__(self, seed=42):
        self.rng = random.Random(seed)
    def numeric_distractors(self, value, count=3):
        v = float(value)
        offsets = [0.5, 0.8, 1.25, 1.5, 2.0, 0.1, 10]
        self.rng.shuffle(offsets)
        out = []
        for o in offsets:
            cand = v * o if o != 10 else v + 10
            text = str(int(cand)) if cand == int(cand) else f"{cand:.1f}"
            if text != str(value) and text not in out:
                out.append(text)
            if len(out) == count: break
        return out
    def category_distractors(self, correct, category, count=3):
        pool = [x for x in BANK.get(category, []) if x != correct]
        ranked = sorted(pool, key=lambda x: -similarity(correct, x))
        return ranked[:count]
    def make_question(self, prompt, correct, category=None):
        if re.fullmatch(r"\d+(\.\d+)?", str(correct)):
            distractors = self.numeric_distractors(correct)
        else:
            distractors = self.category_distractors(correct, category)
        options = distractors + [str(correct)]
        self.rng.shuffle(options)
        avg_sim = (sum(similarity(str(correct), d) for d in distractors)
                   / max(len(distractors), 1))
        difficulty = "Hard" if avg_sim > 0.45 else "Medium" if avg_sim > 0.25 else "Easy"
        return Question(prompt, str(correct), options,
                        options.index(str(correct)), difficulty)
    def make_quiz(self, items):
        return [self.make_question(*item) for item in items]
    def render(self, quiz, show_key=True):
        lines = ["=== AI MCQ Distractor Generator ==="]
        for i, q in enumerate(quiz, 1):
            lines.append(f"Q{i}. {q.prompt}  [{q.difficulty}]")
            for j, opt in enumerate(q.options):
                lines.append(f"   {'ABCD'[j]}. {opt}")
        if show_key:
            key = ", ".join(f"Q{i}={'ABCD'[q.answer_index]}"
                            for i, q in enumerate(quiz, 1))
            lines.append(f"Answer key: {key}")
        return "\n".join(lines)

def main():
    gen = DistractorGenerator(seed=7)
    quiz = gen.make_quiz([
        ("Which is the largest planet in our solar system?", "Jupiter", "planet"),
        ("What is the capital of India?", "New Delhi", "capital"),
        ("Which language is famous for readable syntax and AI libraries?", "Python", "language"),
        ("How many sides does a hexagon have?", "6", None),
        ("Which gas do plants absorb for photosynthesis?", "Carbon dioxide", "gas"),
        ("Who invented the practical light bulb?", "Thomas Edison", "inventor"),
    ])
    print(gen.render(quiz))

if __name__ == "__main__":
    main()
