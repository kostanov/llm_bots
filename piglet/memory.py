type QAPair = dict[str, str]

# user_id -> JSON-список пар {"question": "...", "answer": "..."}
_context: dict[int, list[QAPair]] = {}


def get_history(user_id: int) -> list[QAPair]:
    return list(_context.get(user_id, []))


def append_turn(user_id: int, question: str, answer: str, max_turns: int) -> None:
    history = _context.setdefault(user_id, [])
    history.append({"question": question, "answer": answer})
    if len(history) > max_turns:
        _context[user_id] = history[-max_turns:]


def clear_user(user_id: int) -> None:
    _context.pop(user_id, None)
