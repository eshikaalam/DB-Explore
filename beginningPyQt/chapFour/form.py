#110
import sys
from PyQt6.QtWidgets import (QApplication, QWidget, QLabel,
QPushButton, QDateEdit, QLineEdit, QTextEdit, QComboBox,
QFormLayout, QHBoxLayout)
from PyQt6.QtCore import Qt, QRegularExpression, QDate
from PyQt6.QtGui import QFont, QRegularExpressionValidator
class MainWindow(QWidget):

    def __init__(self):
        super().__init__()
        self.initializeUI()

    def initializeUI(self):
        """Set up the application's GUI."""
        self.setMinimumSize(500, 400)
        self.setWindowTitle("QFormLayout Example")
        self.setUpMainWindow()
        self.show()
    
    def setUpMainWindow(self):
        """Create and arrange widgets in the main window"""
        header_label = QLabel("Appoinment Form")
        header_label.setFont(QFont("Arial", 18))
        header_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.first_name_edit = QLineEdit()
        self.first_name_edit.setPlaceholderText("First")
        self.first_name_edit.textEdited.connect(self.clearText)

        self.last_name_edit = QLineEdit()
        self.last_name_edit.setPlaceholderText("Last")
        self.last_name_edit.textEdited.connect(self.clearText)

        name_h_box = QHBoxLayout()
        name_h_box.addWidget(self.first_name_edit)
        name_h_box.addWidget(self.last_name_edit)

        gender_combo = QComboBox()
        gender_combo.addItems(["Female", "Male"])

        self.phone_edit = QLineEdit()
        self.phone_edit.setInputMask("(999)999-9999;_") #allows integer only from 0 to 9. ;_ terminates input mask and sets empty chars to _.
        self.phone_edit.textEdited.connect(self.clearText)

        self.birthdate_edit = QDateEdit()
        self.birthdate_edit.setDisplayFormat("dd/MM//yyyy")
        self.birthdate_edit.setMaximumDate(QDate.currentDate())
        self.birthdate_edit.setCalendarPopup(True)
        self.birthdate_edit.setDate(QDate.currentDate())

        self.email_edit = QLineEdit()
        self.email_edit.setPlaceholderText(
            "<username>@<domain>.com")
        reg_opt = QRegularExpression()
        regex = QRegularExpression(
            "\\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\\.com\\b", #{3} means exactly 3 character (cor, com, crm etc)
            reg_opt.PatternOption.CaseInsensitiveOption
        )
        self.email_edit.setValidator(
            QRegularExpressionValidator(regex)
        )
        self.email_edit.textEdited.connect(self.clearText)

        extra_info_tedit = QTextEdit()

        self.feedback_label = QLabel("FeedBack")
        submit_button = QPushButton("SUBMIT")
        submit_button.setMaximumWidth(140)
        submit_button.clicked.connect(
            self.checkFormInformation
        )

        submit_h_box = QHBoxLayout()
        submit_h_box.addWidget(self.feedback_label)
        submit_h_box.addWidget(submit_button)

        #organize widgets and layouts in QFormLayout

        main_form = QFormLayout()
        main_form.setFieldGrowthPolicy(
            main_form.FieldGrowthPolicy.AllNonFixedFieldsGrow
        )
        main_form.setFormAlignment(
            Qt.AlignmentFlag.AlignCenter | \
            Qt.AlignmentFlag.AlignTop
        )
        main_form.setLabelAlignment(
            Qt.AlignmentFlag.AlignLeft
        )
        main_form.addRow(header_label)
        main_form.addRow("Name", name_h_box)
        main_form.addRow("Gender", gender_combo)
        main_form.addRow("Date of Birth", self.birthdate_edit)
        main_form.addRow("Phone", self.phone_edit)
        main_form.addRow("Email", self.email_edit)
        main_form.addRow(QLabel("Comments or Messages"))
        main_form.addRow(extra_info_tedit)
        main_form.addRow(submit_h_box)

        self.setLayout(main_form) #set layout for the main window
        

    
    def clearText(self, text):
        self.feedback_label.clear()
    
    def checkFormInformation(self):
        
        if self.first_name_edit.text() == "" or \
            self.last_name_edit.text() == "":
            self.feedback_label.setText(
                "[INFO] Missing names."
            )
        
        elif self.phone_edit.hasAcceptableInput() == False:
            self.feedback_label.setText(
                "[INFO] Phone number entered incorrectly."
            )
        elif self.email_edit.hasAcceptableInput() == False:
            self.feedback_label.setText(
                "[INFO] Email entered incorrectly."
            )
        else:
            self.feedback_label.setText(
                "Info entered scuccesfully."
            )


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    sys.exit(app.exec())