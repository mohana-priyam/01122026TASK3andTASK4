import re


def tokenize(text):
    return set(re.findall(r"\b[a-zA-Z0-9]+\b", text.lower()))


def extractive_answer(question, chunks):
    question_words = tokenize(question)

    best_sentence = ""
    best_score = 0

    for chunk in chunks:
        sentences = re.split(r"(?<=[.!?])\s+", chunk["text"])

        for sentence in sentences:
            sentence_words = tokenize(sentence)

            overlap = len(question_words.intersection(sentence_words))

            if overlap > best_score:
                best_score = overlap
                best_sentence = sentence.strip()

    return best_sentence


def calculate_metrics(question, answer, chunks, ground_truth, expected_source):
    ground_truth_words = tokenize(ground_truth)
    answer_words = tokenize(answer)

    context_words = set()
    relevant_chunks = 0

    for chunk in chunks:
        context_words.update(tokenize(chunk["text"]))

        if chunk["source"] == expected_source:
            relevant_chunks += 1

    context_precision = (
        relevant_chunks / len(chunks) if chunks else 0
    )

    context_recall = (
        len(ground_truth_words.intersection(context_words))
        / len(ground_truth_words)
        if ground_truth_words else 0
    )

    faithfulness = (
        len(answer_words.intersection(context_words))
        / len(answer_words)
        if answer_words else 0
    )

    answer_relevancy = (
        len(answer_words.intersection(ground_truth_words))
        / len(ground_truth_words)
        if ground_truth_words else 0
    )

    return {
        "faithfulness": round(faithfulness, 4),
        "answer_relevancy": round(answer_relevancy, 4),
        "context_precision": round(context_precision, 4),
        "context_recall": round(context_recall, 4)
    }

