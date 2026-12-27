import json
import re


def validate(value, schema, path="$"):
    raise NotImplementedError


def parse_call(name, arguments_json, tools):
    raise NotImplementedError


def error_result(errors):
    raise NotImplementedError
