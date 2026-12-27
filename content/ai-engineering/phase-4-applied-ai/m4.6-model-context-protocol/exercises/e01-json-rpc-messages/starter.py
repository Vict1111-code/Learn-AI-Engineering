import json


class InvalidParams(Exception):
    pass


def classify(msg):
    raise NotImplementedError


def handle_line(line, methods):
    raise NotImplementedError
