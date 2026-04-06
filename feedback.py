def give_feedback(score):
    if score >= 8:
        return "Excellent answer. Very interview ready."
    elif score >= 6:
        return "Good answer. Add more technical points."
    else:
        return "Needs improvement. Practice more."