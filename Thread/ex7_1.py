#displaying Thread name

from threading import Thread, current_thread
import os
def display():
    for i in range(4):
        print("Hello world")

def show():
    for i in range(3):
        print("Welcome")

t1 = Thread(target=display)
t2 = Thread(target=show)

print(t1.name) #object.attribute
print(t2.name)

#changing the thread name

t1.name = "Changed"
print(t1.name)

#changing the main Thread name by creating an object of current_thread
current_thread().name = "MainMain"
print(current_thread().name)
print(os.getpid()) #Id of this current program