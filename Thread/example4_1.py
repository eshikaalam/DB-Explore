#create thread Using Thread class present in threading module

#1. Import the Thread class from the threading module
from threading import Thread

#2. Create a function containing code to be executed in parallel
def display(n, msg):
    for i in range(n):
        print(msg)

#3. Create an object of the Thread class
t1 = Thread(target=display, args=(4, "Hello"))

#4. Start a thread using Start() method
t1.start()

