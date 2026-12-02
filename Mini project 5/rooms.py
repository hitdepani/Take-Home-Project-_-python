"""rooms.py - Puzzle room functions for LogicVault.

Contains the four escape rooms and their helper functions:
1. Prime Door      - Loops, conditions
2. Fibonacci Lock  - Recursion, modules
3. Triangle Gate   - Tuples, lists, conditions
4. Secret File     - Files, strings, dictionaries
"""

import random

PENALTY_SECONDS = 10

WORD_POOL = [
    "key", "door", "lamp", "lock", "vault", "code",
    "gate", "coin", "ring", "book", "gold", "map",
]

PYTHAGOREAN_TRIPLES = [
    (3, 4, 5),
    (5, 12, 13),
    (6, 8, 10),
    (7, 24, 25),
    (8, 15, 17),
    (9, 12, 15),
    (12, 16, 20),
    (15, 20, 25),
]


def is_prime(number: int) -> bool:
    """Return True if number is prime, otherwise False."""
    if number < 2:
        return False
    for divisor in range(2, int(number ** 0.5) + 1):
        if number % divisor == 0:
            return False
    return True


def next_prime(number: int) -> int:
    """Find the smallest prime number strictly greater than number."""
    candidate = number + 1
    while not is_prime(candidate):
        candidate += 1
    return candidate


def room_1_prime_door(player) -> bool:
    """Room 1: Ask the player for the next prime number after a random number."""
    given_number = random.randint(10, 95)
    correct_answer = next_prime(given_number)

    print(f"\nROOM 1: Enter the next prime number after {given_number}.")
    while True:
        user_input = input(">> ").strip()
        if user_input.lower() == "quit":
            return False
        try:
            guess = int(user_input)
        except ValueError:
            player.add_penalty(PENALTY_SECONDS)
            print(f"Invalid input. {PENALTY_SECONDS}-second penalty.")
            continue

        if guess == correct_answer:
            print("Door opened!")
            return True

        player.add_penalty(PENALTY_SECONDS)
        print(f"Wrong. {PENALTY_SECONDS}-second penalty.")


def fibonacci(n: int) -> int:
    """Return the nth Fibonacci number (1-indexed) using recursion."""
    if n <= 2:
        return 1
    return fibonacci(n - 1) + fibonacci(n - 2)


def room_2_fibonacci_lock(player) -> bool:
    """Room 2: Ask the player for the next number in a Fibonacci sequence."""
    start_index = random.randint(1, 5)
    seq_length = random.randint(5, 7)
    sequence = [fibonacci(i) for i in range(start_index, start_index + seq_length)]
    correct_answer = fibonacci(start_index + seq_length)

    seq_display = ", ".join(str(num) for num in sequence)
    print(f"\nROOM 2: {seq_display}, ?")
    while True:
        user_input = input(">> ").strip()
        if user_input.lower() == "quit":
            return False
        try:
            guess = int(user_input)
        except ValueError:
            player.add_penalty(PENALTY_SECONDS)
            print(f"Invalid input. {PENALTY_SECONDS}-second penalty.")
            continue

        if guess == correct_answer:
            print("Door opened!")
            return True

        player.add_penalty(PENALTY_SECONDS)
        print(f"Wrong. {PENALTY_SECONDS}-second penalty.")


def is_right_triangle(sides: tuple) -> bool:
    """Return True if the 3 side lengths form a valid right-angled triangle."""
    a, b, c = sorted(sides)
    return a > 0 and (a + b > c) and (a * a + b * b == c * c)


def generate_triangle_options() -> tuple:
    """Generate 3 triangle tuples where exactly one is right-angled."""
    right_triangle = random.choice(PYTHAGOREAN_TRIPLES)
    options = [right_triangle]

    while len(options) < 3:
        a = random.randint(2, 15)
        b = random.randint(2, 15)
        c = random.randint(max(a, b), a + b - 1)
        candidate = tuple(sorted((a, b, c)))
        if candidate not in options and not is_right_triangle(candidate):
            options.append(candidate)

    random.shuffle(options)
    labels = ["A", "B", "C"]
    labeled_options = dict(zip(labels, options))
    correct_label = next(
        label for label, sides in labeled_options.items() if is_right_triangle(sides)
    )
    return labeled_options, correct_label


def room_3_triangle_gate(player) -> bool:
    """Room 3: Ask the player to pick the right-angled triangle."""
    options, correct_label = generate_triangle_options()

    print("\nROOM 3: Which is a right-angled triangle?")
    option_line = "  ".join(f"{label}. {sides}" for label, sides in options.items())
    print(option_line)

    while True:
        user_input = input(">> ").strip()
        if user_input.lower() == "quit":
            return False

        choice = user_input.upper()
        if choice not in options:
            player.add_penalty(PENALTY_SECONDS)
            print(f"Invalid input. Choose A, B, or C. {PENALTY_SECONDS}-second penalty.")
            continue

        if choice == correct_label:
            print("Door opened!")
            return True

        player.add_penalty(PENALTY_SECONDS)
        print(f"Wrong. {PENALTY_SECONDS}-second penalty.")


def generate_clue_file(filename: str = "clue.txt") -> str:
    """Create clue.txt where exactly one word appears three times."""
    selected_words = random.sample(WORD_POOL, 4)
    target_word = selected_words[0]
    distractors = selected_words[1:]

    words = [target_word] * 3
    for word in distractors:
        count = random.choice([1, 2, 4])
        words.extend([word] * count)

    random.shuffle(words)
    with open(filename, "w", encoding="utf-8") as file:
        file.write(" ".join(words))

    return target_word


def read_clue_file(filename: str = "clue.txt") -> tuple:
    """Read clue file and return (file_content, word_appearing_three_times)."""
    with open(filename, "r", encoding="utf-8") as file:
        content = file.read().strip()

    counts = {}
    for word in content.lower().split():
        counts[word] = counts.get(word, 0) + 1

    triple_words = [word for word, count in counts.items() if count == 3]
    if len(triple_words) != 1:
        raise ValueError("Clue file must contain exactly one word appearing three times.")

    return content, triple_words[0]


def room_4_secret_file(player, clue_file: str = "clue.txt") -> bool:
    """Room 4: Write/read clue.txt and ask which word appears exactly three times."""
    try:
        generate_clue_file(clue_file)
        content, correct_word = read_clue_file(clue_file)
    except (FileNotFoundError, OSError, ValueError) as error:
        print(f"\nError loading clue file: {error}")
        return False

    print(f"\nROOM 4: The file contains: {content}")
    print("Which word appears exactly three times?")

    while True:
        user_input = input(">> ").strip()
        if user_input.lower() == "quit":
            return False

        if not user_input:
            player.add_penalty(PENALTY_SECONDS)
            print(f"Invalid input. {PENALTY_SECONDS}-second penalty.")
            continue

        if user_input.lower() == correct_word:
            print("Door opened!")
            return True

        player.add_penalty(PENALTY_SECONDS)
        print(f"Wrong. {PENALTY_SECONDS}-second penalty.")
