"""Fictional name pools shared by the templates."""

FIRST_NAMES = [
    "Asha", "Daniel", "Mei", "Tomas", "Priya", "Leo", "Amara", "Noah",
    "Ines", "Kenji", "Rafael", "Hana", "Samir", "Elena", "Ravi", "Freya",
]

LAST_NAMES = [
    "Varma", "Brooks", "Lindqvist", "Okafor", "Moreau", "Tanaka", "Reyes",
    "Hassan", "Kovac", "Dubois", "Iyer", "Carver", "Nakamura", "Silva",
]


def full_name(rng) -> str:
    return f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
