"""Führt Startcode und alle 14 Lösungen nacheinander aus. Aufruf im Ordner loesungen: python alle.py"""
from pathlib import Path

ns = {}
for datei in ["start.py", *sorted(p.name for p in Path().glob("aufgabe_*.py"))]:
    print(f"\n===== {datei} =====")
    exec(compile(Path(datei).read_text(encoding="utf-8"), datei, "exec"), ns)
