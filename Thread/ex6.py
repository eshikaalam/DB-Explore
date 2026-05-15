#create threads by extending thread class
from time import sleep
from threading import Thread

videos = ['OOP Syllabus', 'Constructor', 'destructor', 'file handling']

class MyClass(Thread):
    def run(self):
        for vid in videos:
            print(f"{vid} started uploading..")
            sleep(3)
            print(f"{vid} uploaded...")

t1 = MyClass()
t1.start()

for i in range(4):
    sleep(0.5)
    print("Checking copyrights")