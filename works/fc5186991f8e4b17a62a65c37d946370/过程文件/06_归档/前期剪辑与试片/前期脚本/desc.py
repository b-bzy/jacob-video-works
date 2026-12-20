import json,sys
D=json.load(open('cc-tools.json'))
for name in sys.argv[1:]:
 v=D[name];s=v['inputSchema']
 print(name,v['description'][:650],s.get('required'),list(s.get('properties',{})))
