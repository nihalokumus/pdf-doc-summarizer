from transformers import pipeline

classifier = pipeline(
    "zero-shot-classification",
    model="facebook/bart-large-mnli"
)

LABELS = ["tanım", "sonuç", "örnek", "gereksiz"]

def is_important(sentence):
    result = classifier(sentence, LABELS)
    label = result["labels"][0]

    if label in ["tanım", "sonuç"]:
        return True
    return False


def filter_sentences(sentences):
    important = []
    for s in sentences:
        if is_important(s):
            important.append(s)
    return important
