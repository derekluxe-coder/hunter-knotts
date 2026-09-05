import sys, time, json
sys.path.insert(0, 'tools')
import browser_worker as bw
from pan_shots import zoom, drag

if __name__ == '__main__':
    url, base = sys.argv[1], sys.argv[2]
    bw.navigate(url, wait=8)
    time.sleep(3)
    zoom(4)
    # strip down the column in overlapping 260px steps
    for i, dy in enumerate([0, 260, 520, 780]):
        if i:
            drag(0, 260)
        print(bw.screenshot(f'{base}_s{i}'))
