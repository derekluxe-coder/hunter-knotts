import json
d = json.load(open('scratch/nara_w8184/records_search.json'))
dobjs = d['body']['hits']['hits'][0]['_source']['record']['digitalObjects']
for i in (0, 11, 12, 13, 17, 18, 19, 32, 33, 45, 47, 48):
    o = dobjs[i]
    print(f"array[{i}] (=objectPage {i+1}):", o['objectFilename'], o['objectId'], o.get('objectDesignator'))
