import pytest
from solution import compare, parse_requirements

FILE = """# made with pip freeze on 12 March
--index-url https://pypi.org/simple
-r requirements-dev.txt

numpy==2.1.3
pandas == 2.2.3   # the team's version
Scikit_Learn==1.5.2
uvicorn[standard]==0.30.1
tomli==2.0.1 ; python_version < "3.11"
PyYAML==6.0.2
"""


def test_a_frozen_file():
    assert parse_requirements(FILE) == {
        "numpy": "2.1.3", "pandas": "2.2.3", "scikit-learn": "1.5.2",
        "uvicorn": "0.30.1", "tomli": "2.0.1", "pyyaml": "6.0.2",
    }


def test_names_are_normalised_like_pip():
    assert parse_requirements("Foo.Bar__baz==1.0") == {"foo-bar-baz": "1.0"}


@pytest.mark.parametrize("line", ["numpy>=1.26", "pandas", "requests~=2.32", "torch==", "==1.0"])
def test_unpinned_lines_name_their_line(line):
    with pytest.raises(ValueError, match="3"):
        parse_requirements("# header\nnumpy==2.1.3\n" + line + "\n")


def test_pinned_twice():
    assert parse_requirements("numpy==2.1.3\nNumPy==2.1.3\n") == {"numpy": "2.1.3"}
    with pytest.raises(ValueError):
        parse_requirements("numpy==2.1.3\nnumpy==1.26.4\n")


def test_empty_file():
    assert parse_requirements("\n# nothing yet\n") == {}


def test_compare_finds_all_three_kinds():
    required = parse_requirements(FILE)
    installed = {"NumPy": "2.1.3", "pandas": "2.2.2", "scikit-learn": "1.5.2", "uvicorn": "0.30.1",
                 "pyyaml": "6.0.2", "ipython": "8.29.0", "Jinja2": "3.1.4"}
    assert compare(required, installed) == {
        "missing": ["tomli"],
        "wrong": {"pandas": ("2.2.3", "2.2.2")},
        "extra": ["ipython", "jinja2"],
    }


def test_compare_when_everything_matches():
    req = {"numpy": "2.1.3"}
    assert compare(req, {"numpy": "2.1.3"}) == {"missing": [], "wrong": {}, "extra": []}
