#applyign keywords arguments
#1. Import the Thread class from the threading module
from threading import Thread

#2. Create a function containing code to be executed in parallel
def display(n, msg): #t1 thread will execute this
    for i in range(n):
        print(msg)

#3. Create an object of the Thread class
t1 = Thread(target=display, kwargs={'n' : 5,'msg': "Hellow World"})

#4. Start a thread using Start() method
t1.start()

for i in range(4): #main thread will execute this
    print("Welcome")

#Two threads:
#Main Thread: Runs the program and creates threads
# Worker Thread (t1): Executes display()

