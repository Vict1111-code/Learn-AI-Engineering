import json
from string import Template


def render(template, **values):
    raise NotImplementedError


def check(assertion, reply):
    raise NotImplementedError


def run_suite(cases, model):
    raise NotImplementedError
