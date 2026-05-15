#passing args in constructor
#Using constrcutor in the Extended Thread class
#create threads by extending thread class
from time import sleep
from threading import Thread

videos = ['OOP Syllabus', 'Constructor', 'destructor', 'file handling']

class MyClass(Thread):

    def __init__(self, val):
        print("constructor called")
        self.kid = val
        Thread.__init__(self) #parent consctrcutor is also needed to be called with child constructor
    def run(self):
        if self.kid:
            print("Suitable for kids")
        for vid in videos:
            print(f"{vid} started uploading..")
            sleep(3)
            print(f"{vid} uploaded...")

t1 = MyClass(True)
t1.start()

for i in range(4):
    sleep(0.5)
    print("Checking copyrights")