"""Static pre-execution guard for model-written scripts. This is NOT a security sandbox: for untrusted models or
public deployment, run Blender inside a container/VM with no network and a read-only filesystem. The guard only
catches the obvious (imports of os/subprocess/network modules, file writes, eval) and enforces the DSL contract."""
import ast

BANNED_MODULES = {"os", "sys", "subprocess", "socket", "shutil", "requests", "urllib", "http", "ctypes",
                  "pathlib", "importlib", "multiprocessing", "threading", "pickle", "marshal", "webbrowser"}
BANNED_CALLS = {"eval", "exec", "open", "compile", "__import__", "input", "breakpoint"}
BANNED_ATTRS = {"save_as_mainfile", "save_mainfile", "quit_blender", "open_mainfile", "read_homefile", "addon_install"}


def check(code):
    """Return (ok, problems). Requires am3d.new_asset(...) and am3d.finish()."""
    problems = []
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return False, [f"SyntaxError line {e.lineno}: {e.msg}"]
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
            for n in names:
                if n.split(".")[0] in BANNED_MODULES:
                    problems.append(f"Import of '{n}' is not allowed.")
        elif isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Name) and f.id in BANNED_CALLS:
                problems.append(f"Call to '{f.id}()' is not allowed.")
            if isinstance(f, ast.Attribute) and f.attr in BANNED_ATTRS:
                problems.append(f"Call to '.{f.attr}()' is not allowed (the runner saves files).")
        elif isinstance(node, ast.Attribute) and node.attr.startswith("__") and node.attr.endswith("__"):
            problems.append(f"Dunder attribute access '{node.attr}' is not allowed.")
    if "new_asset(" not in code:
        problems.append("Script must start the asset with am3d.new_asset(name).")
    if "finish()" not in code:
        problems.append("Script must end with am3d.finish().")
    return not problems, problems
