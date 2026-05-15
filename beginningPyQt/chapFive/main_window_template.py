#menu bar and icons

import sys, random
from PyQt6.QtWidgets import (QApplication, QMainWindow,
                             QWidget, QLabel, QPushButton, QVBoxLayout)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QAction, QIcon

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.initializeUI()
    
    def initializeUI(self):
        self.setMinimumSize(450, 350)
        self.setWindowTitle("Main Window Template")

        self.setUpMainWindow()
        self.createActions()
        self.createMenu()
        self.show()

      

        #ICON

        info_label = QLabel(
            "Click on the button and select a fruit."
        )
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.images = [
            r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\apple.jpg",
            r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\pineapple.jpg",
            r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\strawberry.jpg",
            r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\watermelon.png"
        ]

        self.icon_button = QPushButton()
        self.icon_button.setIcon(
            QIcon(random.choice(self.images))
        )
        self.icon_button.setIconSize(QSize(60, 60))
        self.icon_button.clicked.connect(
            self.changeButtonIcon
        )

        main_v_box = QVBoxLayout()
        main_v_box.addWidget(info_label)
        main_v_box.addWidget(self.icon_button)

        container = QWidget()
        container.setLayout(main_v_box)
        self.setCentralWidget(container)

    
    def setUpMainWindow(self):
        pass

    def createActions(self):
        """create the application's menu actions"""
        self.quit_act = QAction("&Quit")
        self.quit_act.setShortcut("Ctrl+Q")
        self.quit_act.triggered.connect(self.close)
    
    def createMenu(self):
        """Create the application's menu bar"""
        self.menuBar().setNativeMenuBar(False)

        #create file menu and add actions
        file_menu = self.menuBar().addMenu("File")
        file_menu.addAction(self.quit_act)
    
    def changeButtonIcon(self):
        self.icon_button.setIcon(
            QIcon(random.choice(self.images)))
        self.icon_button.setIconSize(QSize(60, 60))

    
if __name__ == '__main__':

    app = QApplication(sys.argv)
    window = MainWindow()
    sys.exit(app.exec())