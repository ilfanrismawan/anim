import json, sys, time, pathlib
sys.path.insert(0, 'agent')
from llm import ChatModel
import agent as A
res = json.load(open('runs/sidetable_qwen7b_v2/iter_01/result.json', encoding='utf-8'))
critic = ChatModel('http://127.0.0.1:11434/v1', 'qwen2.5vl:7b', temperature=0.0)
t = time.time()
crit = A.vlm_critique(critic, 'a simple wooden side table with four legs and a small drawer', res)
crit['seconds'] = round(time.time() - t, 1)
crit['score'] = A.score(res, crit)
pathlib.Path('runs/sidetable_qwen7b_v2/iter_01/vlm_critique.json').write_text(json.dumps(crit, indent=1, ensure_ascii=False), encoding='utf-8')
print(json.dumps(crit, indent=1, ensure_ascii=False))
