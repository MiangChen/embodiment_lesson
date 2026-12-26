from pathlib import Path
source=Path(__file__).resolve().parents[2]/'lab_furniture'/'tools'/'laminate.py'
exec(compile(source.read_text(),str(source),'exec'),globals())
