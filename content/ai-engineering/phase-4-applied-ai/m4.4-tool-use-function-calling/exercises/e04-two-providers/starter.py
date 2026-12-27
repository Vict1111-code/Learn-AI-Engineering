import json


def to_openai(tools):
    raise NotImplementedError


def to_anthropic(tools):
    raise NotImplementedError


def calls_from_openai(response):
    raise NotImplementedError


def calls_from_anthropic(response):
    raise NotImplementedError


def results_for_openai(results):
    raise NotImplementedError


def results_for_anthropic(results):
    raise NotImplementedError


def done(provider, response):
    raise NotImplementedError
