import importlib
import subprocess
import sys
import os
import ast
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()
issues = []

console.print(Panel.fit("🤖 Aiogram 3 Bot QA System", style="bold cyan"))

# ------------------------------------------------
# 1️⃣ Boot main.py
# ------------------------------------------------
console.print("\n[bold]🚀 Booting bot (safe mode)...[/bold]")

try:
    os.environ["BOT_TOKEN"] = "TEST_TOKEN"
    import app.main

    console.print("[green]✓ Bot booted successfully[/green]")
except Exception as e:
    console.print("[red]✗ Bot failed to start[/red]")
    issues.append(("main.py", str(e)))

# ------------------------------------------------
# 2️⃣ Check FSM states
# ------------------------------------------------
console.print("\n[bold]🧠 Checking FSM states...[/bold]")
try:
    states = importlib.import_module("app.states")
    for attr in dir(states):
        obj = getattr(states, attr)
        if hasattr(obj, "__mro__") and "StatesGroup" in str(obj.__mro__):
            console.print(f"✓ State group: {attr}")
except Exception as e:
    issues.append(("states", str(e)))

# ------------------------------------------------
# 3️⃣ Check handlers
# ------------------------------------------------
console.print("\n[bold]🎯 Scanning handlers...[/bold]")

for root, _, files in os.walk("app/handlers"):
    for file in files:
        if file.endswith(".py"):
            name = file.replace(".py", "")
            try:
                importlib.import_module(f"app.handlers.{name}")
                console.print(f"✓ {name}")
            except Exception as e:
                issues.append((f"handler:{name}", str(e)))

# ------------------------------------------------
# 4️⃣ Check keyboards
# ------------------------------------------------
console.print("\n[bold]⌨️ Checking keyboards...[/bold]")
try:
    kb = importlib.import_module("app.keyboards")
    if not dir(kb):
        issues.append(("keyboards", "No keyboards defined"))
    else:
        console.print("✓ Keyboards module loaded")
except Exception:
    issues.append(("keyboards", "Missing keyboards.py"))

# ------------------------------------------------
# 5️⃣ Static audit
# ------------------------------------------------
console.print("\n[bold]🔍 Static audit[/bold]")

for root, _, files in os.walk("app"):
    for file in files:
        if file.endswith(".py"):
            path = os.path.join(root, file)
            try:
                with open(path, "r", encoding="utf-8") as f:
                    tree = ast.parse(f.read())
                    for node in ast.walk(tree):
                        if isinstance(node, ast.FunctionDef):
                            if (
                                node.name.endswith("handler") is False
                                and "handlers" in path
                            ):
                                issues.append(
                                    (file, f"Function '{node.name}' is not a handler")
                                )
            except Exception as e:
                issues.append((file, str(e)))

# ------------------------------------------------
# 6️⃣ Run pytest
# ------------------------------------------------
console.print("\n[bold]🧪 Running pytest[/bold]")

result = subprocess.run(["pytest", "tests"], capture_output=True, text=True)

if result.returncode != 0:
    issues.append(("pytest", "Some tests failed"))
    console.print(result.stdout)

# ------------------------------------------------
# 📊 Final report
# ------------------------------------------------
if issues:
    table = Table(title="⚠️ Vulnerabilities & Issues")
    table.add_column("Component")
    table.add_column("Problem")

    for i in issues:
        table.add_row(i[0], i[1])

    console.print(table)
    console.print(Panel.fit("❌ BOT IS NOT SAFE TO DEPLOY", style="bold red"))
    sys.exit(1)
else:
    console.print(Panel.fit("✅ BOT IS PRODUCTION READY", style="bold green"))
    sys.exit(0)
