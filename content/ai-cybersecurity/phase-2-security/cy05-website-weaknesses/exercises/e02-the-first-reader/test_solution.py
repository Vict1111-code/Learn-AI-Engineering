import pytest
from solution import look


@pytest.mark.parametrize("line", [
    'db.execute(f"SELECT * FROM t WHERE n = \'{n}\'")',
    'db.execute("SELECT * FROM t WHERE n = " + n)',
    'db.execute("SELECT * FROM t WHERE n = %s" % n)',
    'db.execute("SELECT * FROM t WHERE n = {}".format(n))',
    'db().cursor().executemany(f"INSERT INTO {t} VALUES (?)", rows)',
    'self.db.executescript("DROP TABLE " + t)',
])
def test_glued_sql(line):
    assert look(line) == [(1, "glued SQL")]


@pytest.mark.parametrize("line", [
    'db.execute("SELECT * FROM t WHERE n = ?", (n,))',
    'db.execute(f"SELECT 1")',
    'db.execute(QUESTIONS[x])',
    'print(f"execute {n}")',
    '# db.execute(f"SELECT {n}")',
    'text = "db.execute(f\'{n}\')"',
    'db.execute("SELECT ?", (f"%{n}%",))',
    'db.execute()',
])
def test_no_false_alarm_for_sql(line):
    assert look(line) == []


def test_the_call_can_have_many_lines():
    assert look('x = 1\ndb.execute(\n    f"SELECT {x}"\n)\n') == [(2, "glued SQL")]


@pytest.mark.parametrize("line,reason", [
    ("os.system('convert ' + name)", "shell"),
    ("os.system('ls')", "shell"),
    ("subprocess.run(command, shell=True)", "shell"),
    ("Markup(text)", "unescaped HTML"),
    ("markupsafe.Markup(f'<b>{x}</b>')", "unescaped HTML"),
    ("render_template_string('Hello ' + name)", "template from data"),
    ("flask.render_template_string(page)", "template from data"),
    ("app.run(debug=True)", "debug mode"),
    ("app.secret_key = 'abc'", "secret in the code"),
    ("SECRET_KEY = 'abc'", "secret in the code"),
    ("MY_SECRET_KEY = other = 'abc'", "secret in the code"),
])
def test_other_reasons(line, reason):
    assert look(line) == [(1, reason)]


@pytest.mark.parametrize("line", [
    "system('ls')", "subprocess.run(['ls'], shell=False)", "Markup('<b>fixed</b>')", "render_template_string('Hello {{ n }}', n=n)",
    "render_template('a.html', x=x)", "app.run(debug=False)", "app.secret_key = os.environ['KEY']", "secret_key_length = 32", "title = 'secret_key'",
])
def test_no_false_alarm(line):
    assert look(line) == []


def test_sorted_and_only_once():
    source = "app.run(debug=True)\ndb.execute(f'{a}'); db.execute(f'{b}')\nos.system(x)\nsubprocess.run(f(debug=True), shell=True)\n"
    assert look(source) == [(1, "debug mode"), (2, "glued SQL"), (3, "shell"), (4, "debug mode"), (4, "shell")]


def test_the_code_is_never_run(tmp_path):
    target = tmp_path / "it_ran"
    look(f"open({str(target)!r}, 'w').write('x')\nraise SystemExit")
    assert not target.exists()


@pytest.mark.parametrize("source", ["def broken(:", "x = = 1", "\0"])
def test_broken_code(source):
    with pytest.raises(ValueError) as problem:
        look(source)
    assert type(problem.value) is ValueError


def test_an_empty_file():
    assert look("") == []
