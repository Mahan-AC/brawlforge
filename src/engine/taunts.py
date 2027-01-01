import random

FALLBACK_TAUNTS = {
    1: (
        "Your courage is louder than your skill.",
        "I have seen insects pose greater threats.",
    ),
    2: (
        "A god does not fear a stain like you.",
        "Your resistance only delays the inevitable.",
    ),
    3: (
        "The void has already claimed what remains of you.",
        "Your fate was sealed before you entered this world.",
    ),
}


def fallback_taunt(phase):
    """Choose a short fallback taunt for the current boss phase."""
    taunts = FALLBACK_TAUNTS.get(phase, FALLBACK_TAUNTS[1])
    return random.choice(taunts)
