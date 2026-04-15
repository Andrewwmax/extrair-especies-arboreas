import concurrent.futures
import time

def my_gen():
    for i in range(10):
        print(f"Generating {i}")
        time.sleep(0.1)
        yield i

def process(x):
    print(f"Processing {x}")
    time.sleep(1)

with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
    for _ in executor.map(process, my_gen()):
        pass
