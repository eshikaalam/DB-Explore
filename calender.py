import sys
from PyQt6 import QtWidgets as qtw
from PyQt6 import QtGui  as qtg
from PyQt6 import QtCore as qtc


class MainWindow(qtw.QWidget):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("My calender App")
        self.resize(800, 600)

        #------creating the widgets----
        self.calender = qtw.QCalendarWidget()
        self.event_list = qtw.QListWidget()
        self.event_title = qtw.QLineEdit()
        self.event_category = qtw.QComboBox()
        self.event_time = qtw.QTimeEdit(qtc.QTime(8, 0))
        self.allday_check = qtw.QCheckBox('All day')
        self.event_detail = qtw.QTextEdit()
        self.add_button = qtw.QPushButton('Add/Update')
        self.del_button = qtw.QPushButton('Delete')

        #add event categories

        self.event_category.addItems(
            ['Select category', 'New Category', 'Work',
             'Meeting', 'Doctor', 'Family']
        )
        #disable first category to use as placholder
        self.event_category.model().item(0).setEnabled(False)

        #adding signaling : QUIT button-------
        self.quitbutton = qtw.QPushButton('Quit')
        self.quitbutton.clicked.connect(self.close) #method of QWidget class, which causes window to close upon signal(clicked)


#-----------Layout----------------

        main_layout = qtw.QHBoxLayout()
        self.setLayout(main_layout)
        main_layout.addWidget(self.calender)

        self.calender.setSizePolicy(
            qtw.QSizePolicy.Policy.Expanding,
            qtw.QSizePolicy.Policy.Expanding
        )

        right_layout = qtw.QVBoxLayout()
        main_layout.addLayout(right_layout)
        right_layout.addWidget(qtw.QLabel('Events on Date'))
        right_layout.addWidget(self.event_list)

        self.event_list.setSizePolicy(
            qtw.QSizePolicy.Policy.Expanding,
            qtw.QSizePolicy.Policy.Expanding
        )

        event_form = qtw.QGroupBox('Event')
        right_layout.addWidget(event_form)
        event_form_layout = qtw.QGridLayout()
        event_form.setLayout(event_form_layout)

        event_form_layout.addWidget(self.event_title, 1, 1, 1, 3)
        event_form_layout.addWidget(self.event_category, 2, 1)
        event_form_layout.addWidget(self.event_time, 2, 2)
        event_form_layout.addWidget(self.allday_check, 2, 3)
        event_form_layout.addWidget(self.event_detail, 3, 1, 1, 3)
        event_form_layout.addWidget(self.add_button, 4, 2)
        event_form_layout.addWidget(self.del_button, 4, 3)
        event_form_layout.addWidget(self.quitbutton)

        self.entry1 = qtw.QLineEdit()
        self.entry2 = qtw.QLineEdit()
        right_layout.addWidget(self.entry1)
        right_layout.addWidget(self.entry2)
        self.entry1.textChanged.connect(self.entry2.setText)
        self.entry2.textChanged.connect(print)

        #---------signals can be connected to other signals------

        self.entry1.editingFinished.connect(lambda: print('editing finished'))
        self.entry2.returnPressed.connect(self.entry1.editingFinished)




        self.show()



if __name__ == '__main__':
    app = qtw.QApplication(sys.argv)
    mw = MainWindow()
    sys.exit(app.exec())
