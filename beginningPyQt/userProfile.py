import sys
from PyQt6.QtWidgets import QApplication, QWidget, QLabel
from PyQt6.QtGui import QFont, QPixmap


class MainWindow(QWidget):

    def __init__(self):
        super().__init__()
        self.initializeUI()
    
    def initializeUI(self):
        self.setGeometry(50, 50, 270, 410)
        self.setWindowTitle("User Profile GUI")

        self.setUpMainWindow()
        self.show()
    
    #code for createImageLables() in the User Profile GUI

    def createImageLabels(self):
        """Open image files and create image labels"""
        images = [
    r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\skyblue.jpg",
     r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\user_profile.png"
]
        
        for image in images:
            try:
                with open(image): #tries to open the image file
                    label = QLabel(self)
                    pixmap = QPixmap(image) #loads the image file into QPixmap object, to display images
                    scaled = pixmap.scaled(
                        self.width(), 120
                    ) #shrinking image so it does not get cropped
                    label.setPixmap(scaled)
                    label.resize(self.width(), 120)

        
                    

                    if image == r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\user_profile.png":
                        scaled_pixmap = pixmap.scaledToWidth(120) #shrinking image so it does not get cropped
                        label.setPixmap(scaled_pixmap)
                        label.move(80, 30) # move 100 pixel for left, move 120 pixel from top
                        label.resize(140, 140)
            
            except FileNotFoundError as error:
                print(f"Image not found.\nError: {error}")
    
    def setUpMainWindow(self):

        self.createImageLabels()

        user_label = QLabel(self)
        user_label.setText("John Doe")
        user_label.setFont(QFont("Arial", 20))
        user_label.move(80, 160)

        bio_label = QLabel(self)
        bio_label.setText("Biography")
        bio_label.setFont(QFont("Arial", 15))
        bio_label.move(15, 190)

        about_label = QLabel(self)
        about_label.setText("A software Engineer with 10 years experience creating awesome code.")
        about_label.setWordWrap(True)
        about_label.move(15, 210)

        skill_label = QLabel(self)
        skill_label.setText("Skills")
        skill_label.setFont(QFont("Arial", 15))
        skill_label.move(15, 260)

        language_label = QLabel(self)
        language_label.setText("Python | PHP | SQL | JavaScript")
        language_label.move(15, 280)

        experience_label = QLabel(self)
        experience_label.setText("Experience")
        experience_label.setFont(QFont("Arial", 15))
        experience_label.move(15, 310)

        developer_label = QLabel(self)
        developer_label.setText("Python Developer")
        developer_label.setFont(QFont("Arial", 10))
        developer_label.move(15, 335)

        dev_dates_label = QLabel(self)
        dev_dates_label.setText("Mar 2011 - Present")
        dev_dates_label.setFont(QFont("Arial", 8))
        dev_dates_label.move(15, 350)

        driver_label = QLabel(self)
        driver_label.setText("Pizz Delivery Driver")
        driver_label.move(15, 370)

        driver_dates_label = QLabel(self)
        driver_dates_label.setText("Aug 2015 - Dec 2017")
        driver_dates_label.setFont(QFont("Arial", 8))
        driver_dates_label.move(15, 385)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    sys.exit(app.exec())