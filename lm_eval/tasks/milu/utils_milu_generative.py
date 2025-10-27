def doc_to_text(doc) -> str:
    """
    Question: <question>
    Choices:
    A. <option1>
    B. <option2>
    C. <option3>
    D. <option4>
    Answer: (respond with just the letter)
    """
    choices = [doc["option1"], doc["option2"], doc["option3"], doc["option4"]]
    option_choices = {
        "A": choices[0],
        "B": choices[1],
        "C": choices[2],
        "D": choices[3],
    }

    prompt = "Question: " + doc["question"] + "\nChoices:\n"
    for choice, option in option_choices.items():
        prompt += f"{choice.upper()}. {option}\n"
    prompt += "Answer: (respond with just the letter)"

    return prompt


def doc_to_target(doc) -> str:
    """
    Returns the letter (A, B, C, or D) of the correct answer
    """
    target = doc["target"]
    option_number = ['1', '2', '3', '4'].index(target.split("option")[1])
    return ['A', 'B', 'C', 'D'][option_number]


def process_results_gen(doc, results):
    """
    Process results for generative evaluation.
    Accepts the model's generated answer and checks if it matches the gold answer.
    """
    gold = doc_to_target(doc)
    pred = results[0].strip()

    # Extract just the letter if the model generated more
    # Look for A, B, C, or D anywhere in the response
    for char in pred.upper():
        if char in ['A', 'B', 'C', 'D']:
            pred = char
            break
    else:
        # If no valid letter found, mark as incorrect
        pred = ""

    return {"acc": 1.0 if pred == gold else 0.0}


def doc_to_text_cot(doc) -> str:
    """
    CoT version: Asks for step-by-step reasoning before answering.
    """
    choices = [doc["option1"], doc["option2"], doc["option3"], doc["option4"]]
    option_choices = {
        "A": choices[0],
        "B": choices[1],
        "C": choices[2],
        "D": choices[3],
    }

    prompt = "Question: " + doc["question"] + "\nChoices:\n"
    for choice, option in option_choices.items():
        prompt += f"{choice.upper()}. {option}\n"
    prompt += "\nLet's think step by step, then provide your final answer as 'Answer: (X)' where X is the letter."

    return prompt


def process_results_gen_cot(doc, results):
    """
    Process results for CoT generative evaluation.
    Extracts answer from "Answer: (X)" format or falls back to finding any A/B/C/D.
    """
    gold = doc_to_target(doc)
    pred_text = results[0].strip()

    # Try to extract from "Answer: (X)" format first
    import re
    answer_match = re.search(r'Answer:\s*\(?([A-Da-d])\)?', pred_text)

    if answer_match:
        pred = answer_match.group(1).upper()
    else:
        # Fall back to finding first A/B/C/D in the response
        pred = ""
        for char in pred_text.upper():
            if char in ['A', 'B', 'C', 'D']:
                pred = char
                break

    return {"acc": 1.0 if pred == gold else 0.0}
