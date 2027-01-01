import json


def parse_label(text, categories):
    return json.loads(text)


def label_document(text, model, categories, max_repairs=1):
    raise NotImplementedError


def label_report(labels):
    raise NotImplementedError
