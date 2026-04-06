def calculate_confidence(answer):
    words = len(answer.split())

    if words > 80:
        return 90
    elif words > 40:
        return 75
    elif words > 20:
        return 60
    else:
        return 40