from threading import Thread, main_thread, active_count, enumerate
import os
def display():
    print("main thread details: ",main_thread())
    for i in range(4):
        print("Hello world")

def show():
    for i in range(3):
        print("Welcome")

t1 = Thread(target=display)
print("Before: ", t1.is_alive())
t1.start()
print("After: ", t1.is_alive())
print("Number of running threads: ", active_count())
print("Details: ", enumerate())



