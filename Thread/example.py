import threading

print(threading.current_thread()) #here current thread is aslo the main thread
#prints object of current thread, with thread id

print(threading.current_thread().name) 
#name is the attribute of threading.Thread() class 

print(threading.current_thread().ident) #identity number that varries each time

print(threading.current_thread().is_alive()) #checks if the thread has started
