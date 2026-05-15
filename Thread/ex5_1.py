#using static method
#creating thread for methods inside a class

from threading import Thread

class Example:
   #@classmethod
    @staticmethod
    def display(n): #self will be passed automatically
        for i in range(n):
            print("Hello world")

t1 = Thread(target=Example.display, args=(5, ))
t1.start()

for i in range(5):
    print("Welcome")
