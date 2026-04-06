def evaluate_answer(question, answer):
    keywords = {
        "OOP": ["inheritance", "polymorphism", "encapsulation"],
        "SQL": ["join", "table", "query"]
    }

    score = 5

    for key, words in keywords.items():
        for word in words:
            if word.lower() in answer.lower():
                score += 1

    return min(score, 10)