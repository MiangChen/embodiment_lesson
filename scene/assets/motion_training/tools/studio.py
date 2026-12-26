from pathlib import Path
file2=Path(__file__).resolve().parents[2]/'lab_furniture'/'tools'/'studio.py'
exec(compile(file2.read_text(),str(file2),'exec'),globals())
