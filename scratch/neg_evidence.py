import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw
import obit_flow

# N024 evidence: william walker 1908 obit-index results
rows = obit_flow.do_search('William', 'Walker', '1908')
for r in rows[:2]:
    print(json.dumps(r))
print(bw.screenshot('n024_william_walker_1908_obitsearch'))
time.sleep(2)
# N025 evidence: mary walker 1928
rows = obit_flow.do_search('Mary', 'Walker', '1928')
print(bw.screenshot('n025_mary_walker_1928_obitsearch'))
