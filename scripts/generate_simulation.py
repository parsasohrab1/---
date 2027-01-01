import json
from app.simulation import write_population
print(json.dumps(write_population(),ensure_ascii=False,indent=2))
