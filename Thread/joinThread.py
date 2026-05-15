#Helps mainitaing order (which will execute after which)
from threading import Thread

def display():
    for i in range(5):
        print("Welcome")

def show():
    for i in range(5):
        print("Let's start the program")

t1 = Thread(target=display)
t2 = Thread(target=show)

t1.start() 
t1.join() #t2 won't start, untill t1 execution is over
t2.start()
t2.join() #untill t2 execution is over, let other execution not start(in this case, it is the mian thread)

for i in range(5):
    print("Hellow World")