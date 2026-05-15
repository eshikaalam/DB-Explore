#storing results and access them 
from time import sleep
from threading import Thread

videos = ['OOP Syllabus', 'Constructor', 'destructor', 'file handling']

class MyClass(Thread):

    def __init__(self, val):
        print("constructor called")
        self.kid = val
        Thread.__init__(self) #parent consctrcutor is also needed to be called with child constructor
    def run(self):
        a = 10
        b = 10
        if self.kid:
            print("Suitable for kids")
        for vid in videos:
            print(f"{vid} started uploading..")
            sleep(1)
            print(f"{vid} uploaded...")
        
        self.temp = a+b

t1 = MyClass(False)
t1.start()
sleep(10) #so that print() does not get executed before t1.start()
print("Result: ", t1.temp)