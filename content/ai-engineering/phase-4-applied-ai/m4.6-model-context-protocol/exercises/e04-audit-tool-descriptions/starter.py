import hashlib
import json
import re
import unicodedata


def fingerprint(tool):
    raise NotImplementedError


def texts(tool):
    raise NotImplementedError


def flags(tool, other_tool_names=()):
    raise NotImplementedError


def audit(pins, tools, other_tool_names=()):
    raise NotImplementedError
