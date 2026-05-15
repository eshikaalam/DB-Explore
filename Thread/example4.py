#create thread Using Thread class present in threading module

#1. Import the Thread class from the threading module
from threading import Thread

#2. Create a function containing code to be executed in parallel
def display():
    for i in range(4):
        print("hello world")

#3. Create an object of the Thread class
t1 = Thread(target=display)

#4. Start a thread using Start() method
t1.start()

