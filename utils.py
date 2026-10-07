import nltk
from nltk.tokenize import TreebankWordTokenizer, TreebankWordDetokenizer


tokenizer = TreebankWordTokenizer()
detokenizer = TreebankWordDetokenizer()


def poopify_text(text):

    words = tokenizer.tokenize(text)

    tagged_words = nltk.pos_tag(words)

    result = []
    replaced_something = False

    for word, tag in tagged_words:

        # Singular common noun
        # NN = noun, singular
        if tag == "NN":
            result.append("poop")
            replaced_something = True

        # Plural common noun
        # NNS = noun, plural
        elif tag == "NNS":
            result.append("poops")
            replaced_something = True

        # Singular proper noun
        # Example: Steve, Walmart
        elif tag == "NNP":
            result.append("poop")
            replaced_something = True

        # Plural proper noun
        # Example: Americans, Kardashians
        elif tag == "NNPS":
            result.append("poops")
            replaced_something = True

        # Adjectives
        # JJ  = adjective
        # JJR = comparative adjective
        # JJS = superlative adjective
        elif tag in ("JJ", "JJR", "JJS"):
            result.append("poopy")
            replaced_something = True

        else:
            result.append(word)

    transformed_text = detokenizer.detokenize(result)

    return transformed_text, replaced_something