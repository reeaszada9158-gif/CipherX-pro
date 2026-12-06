
def validate_rails(rails):
    if isinstance(rails, bool) or not isinstance(rails, int):
        raise TypeError("Rails must be an integer.")

    if rails < 1:
        raise ValueError("Rails must be at least 1.")


def get_pattern(length, rails):
    if rails == 1:
        return [0] * length

    pattern = []
    current_rail = 0
    direction = 1

    for _ in range(length):
        pattern.append(current_rail)

        if current_rail == 0:
            direction = 1
        elif current_rail == rails - 1:
            direction = -1

        current_rail += direction

    return pattern


def encrypt(plain_text, rails):
    if not isinstance(plain_text, str):
        raise TypeError("Text must be a string.")

    validate_rails(rails)

    pattern = get_pattern(len(plain_text), rails)
    rows = [[] for _ in range(rails)]

    for char, rail in zip(plain_text, pattern):
        rows[rail].append(char)

    return "".join("".join(row) for row in rows)


def decrypt(cipher_text, rails):
    if not isinstance(cipher_text, str):
        raise TypeError("Text must be a string.")

    validate_rails(rails)

    pattern = get_pattern(len(cipher_text), rails)

    counts = [
        pattern.count(rail)
        for rail in range(rails)
    ]

    segments = []
    position = 0

    for count in counts:
        segments.append(cipher_text[position:position + count])
        position += count

    positions = [0] * rails
    result = []

    for rail in pattern:
        index = positions[rail]
        result.append(segments[rail][index])
        positions[rail] += 1

    return "".join(result)
