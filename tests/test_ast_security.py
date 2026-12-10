"""AST-002: o analisador precisa enxergar chamadas por atributo e escapes."""

from stanza.nlp.engine import StanzaLinguisticEngine

nlp = StanzaLinguisticEngine()


def test_subprocess_popen_shell_true_flagged():
    rep = nlp.analyze_python_ast("import subprocess\nsubprocess.Popen('ls', shell=True)")
    assert any("subprocess.Popen" in w for w in rep.security_warnings)


def test_subprocess_run_shell_true_flagged():
    rep = nlp.analyze_python_ast("import subprocess\nsubprocess.run('ls', shell=True)")
    assert any("subprocess.run" in w for w in rep.security_warnings)


def test_subprocess_run_without_shell_is_clean():
    rep = nlp.analyze_python_ast("import subprocess\nsubprocess.run(['ls', '-la'])")
    assert rep.security_warnings == []
    assert rep.sandbox_escapes == []


def test_pickle_and_marshal_loads_flagged():
    for code in ("import pickle\npickle.loads(data)", "import marshal\nmarshal.loads(data)"):
        rep = nlp.analyze_python_ast(code)
        assert len(rep.security_warnings) >= 1, code


def test_yaml_load_flagged_but_safe_load_is_clean():
    bad = nlp.analyze_python_ast("import yaml\nyaml.load(f)")
    assert any("yaml.load" in w for w in bad.security_warnings)
    good = nlp.analyze_python_ast("import yaml\nyaml.safe_load(f)")
    assert good.security_warnings == []


def test_sandbox_escape_dunder_attributes_flagged():
    rep = nlp.analyze_python_ast("().__class__.__bases__[0].__subclasses__()")
    assert len(rep.sandbox_escapes) >= 1
    assert any("__class__" in e for e in rep.sandbox_escapes)


def test_os_system_and_eval_exec_still_flagged():
    for code in ("import os\nos.system('ls')", "eval('1+1')", "exec('x=1')"):
        rep = nlp.analyze_python_ast(code)
        assert len(rep.security_warnings) >= 1, code


def test_safe_code_is_clean():
    code = (
        "import json, ast, subprocess\n"
        "data = json.loads('{}')\n"
        "value = ast.literal_eval('[1, 2]')\n"
        "subprocess.run(['echo', 'ok'])\n"
    )
    rep = nlp.analyze_python_ast(code)
    assert rep.is_valid_python is True
    assert rep.security_warnings == []
    assert rep.sandbox_escapes == []


def test_async_function_still_counted():
    code = "async def buscar(url):\n    return await pegar(url)\n"
    rep = nlp.analyze_python_ast(code)
    assert "buscar" in rep.functions
