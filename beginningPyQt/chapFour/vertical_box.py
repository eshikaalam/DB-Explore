import sys
from PyQt6.QtWidgets import (QApplication, QWidget, QLabel, 
                             QCheckBox, QPushButton, QButtonGroup, QVBoxLayout)

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

class MainWindow(QWidget):

    def __init__(self):
        super().__init__()
        self.initializeUI()

    def initializeUI(self):

        self.setMinimumSize(350, 200)
        self.setWindowTitle("QVBoxLayout Example")

        self.setUpMainWindow()
        self.show()
    
    def setUpMainWindow(self):

        header_label = QLabel("Chez PyQt6")
        header_label.setFont(QFont("Arial", 18))
        header_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        question_label = QLabel(
            "How would you rate your service?"
        )
        question_label.setAlignment(Qt.AlignmentFlag.AlignTop)

        ratings = ["Satisfied", "Average", "Not Satisfied"]
        rating_group = QButtonGroup(self)

        rating_group.buttonClicked.connect(
            self.checkboxClicked
        )

        self.confirm_button = QPushButton("Confirm")
        self.confirm_button.setEnabled(False)
        self.confirm_button.clicked.connect(self.close)

        main_v_box = QVBoxLayout()
        main_v_box.addWidget(header_label)
        main_v_box.addWidget(question_label)

        for cb in range(len(ratings)):
            rating_cb = QCheckBox(ratings[cb])
            rating_group.addButton(rating_cb)
            main_v_box.addWidget(rating_cb)
        
        main_v_box.addWidget(self.confirm_button)
        self.setLayout(main_v_box)
    
    def checkboxClicked(self, button):
        print(button.text())
        self.confirm_button.setEnabled(True)
    
if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    sys.exit(app.exec())