import sys
from PyQt6 import QtWidgets as qtw
from PyQt6 import QtGui  as qtg
from PyQt6 import QtCore as qtc

 #---------putting input constraints: QValidator--------

class IPv4Validator(qtg.QValidator):
    """Enforce entry of IPv4 Addresses"""
    def validate(self, string, index):
        octets = string.split('.')

        if len(octets) > 4:
            state = qtg.QValidator.State.Invalid

        elif not all([x.isdigit() for x in octets if x != '']):
            state = qtg.QValidator.State.Invalid
        
        elif not all([0 <= int(x) <= 255 for x in octets if x!= '']):
            state = qtg.QValidator.State.Invalid
        
        elif len(octets) <4:
            state = qtg.QValidator.State.Intermediate

        elif any([x == '' for x in octets]):
            state = qtg.QValidator.State.Intermediate

        else:
            state = qtg.QValidator.State.Acceptable
        
        return (state, string, index)
    
#--------Qspinbox for discrete list of strings---------

class ChoiceSpinBox(qtw.QSpinBox):

    def __init__(self, choices, *args, **kwargs): #keywords arguments
        self.choices = choices
        super().__init__(
            *args,
            maximum = len(self.choices) -1,
            minimum = 0,
            **kwargs
        )

    def valueFromText(self, text):
        return self.choices.index(text)
        
    def textFromValue(self, value):
        try:
            return self.choices[value]
            
        except IndexError:
            return '!Error'
        
    def validate(self, string, index):
        if string in self.choices:
            state = qtg.QValidator.State.Acceptable
            
        elif any([v.startswith(string) for v in self.choices]):
            state = qtg.QValidator.State.Intermediate
            
        else:
            state = qtg.QValidator.State.Invalid
            
        return (state, string, index)

    


class MainWindow(qtw.QWidget):

    def __init__(self):
        super().__init__()

        #main UI code written here

        #----creating a widget----
        subwidget = qtw.QWidget(self, toolTip='This is my widget') #self is the reference of parent widget
        window = qtw.QWidget(cursor=qtc.Qt.CursorShape.CrossCursor)
        window.setFixedSize(200,200)
        window.setWindowFlags(qtc.Qt.WindowType.Sheet|qtc.Qt.WindowType.Popup)

        label = qtw.QLabel('<b>Hello Widgets!</b>', self, margin=10)
        label.setFixedSize(150, 40)

        line_edit = qtw.QLineEdit(
            'default value',
            self,
            placeholderText= 'Type here',
            clearButtonEnabled=True,
            maxLength=20 
        )
        # more flexible sizing when different fonts, styles are used
        line_edit.setMinimumSize(150, 15)
        line_edit.setMaximumSize(500, 50)

        button = qtw.QPushButton("Press button", 
                                 self,
                                 checkable= True,
                                 checked = True,
                                 shortcut = qtg.QKeySequence('Ctrl+p')
                                 )
        
        combobox = qtw.QComboBox(self,
                                 editable= True,
                                 insertPolicy= qtw.QComboBox.InsertPolicy.InsertAtTop
                                 )
        combobox.addItem('Lemon', 1)
        combobox.addItem('Peach', 2)
        combobox.addItem('Berry', qtw.QWidget)
        combobox.insertItem(1, 'Radish', 2)

        text_edit = qtw.QTextEdit(self)
        text_edit.setAcceptRichText(False)
        text_edit.setPlaceholderText("Enter your text here")
        text_edit.setLineWrapMode(qtw.QTextEdit.LineWrapMode.FixedColumnWidth)
        text_edit.setLineWrapColumnOrWidth(40)

        datetimebox = qtw.QDateTimeEdit(
            self,
            date = qtc.QDate.currentDate(),
            time = qtc.QTime(12, 30),
            calendarPopup = True,
            maximumDate = qtc.QDate(2030, 1, 1),
            maximumTime = qtc.QTime(17, 0),
            displayFormat = 'yyyy-MM-dd HH:mm'
        )
            
          

        spinbox = qtw.QSpinBox(
            self,
            value = 12,
            maximum = 100,
            minimum = 10,
            prefix = '$',
            suffix = ' + Tax',
            singleStep = 5
        )
        #giving fixed width, so widget next to it can spand
        spinbox.setSizePolicy(qtw.QSizePolicy.Policy.Fixed, qtw.QSizePolicy.Policy.Preferred)


        layout = qtw.QVBoxLayout()
        self.setLayout(layout)

        layout.addWidget(label)
        layout.addWidget(line_edit)

        sublayout = qtw.QHBoxLayout()
        layout.addLayout(sublayout)
        sublayout.addWidget(button)
        sublayout.addWidget(combobox)

        grid_layout = qtw.QGridLayout()
        layout.addLayout(grid_layout)

        grid_layout.addWidget(spinbox, 0, 0)
        grid_layout.addWidget(datetimebox, 0, 1)
        grid_layout.addWidget(text_edit, 1, 0, 2, 2)


        #--------QFORMLayout----------

        form_layout = qtw.QFormLayout()
        layout.addLayout(form_layout)

        form_layout.addRow('Item 1', qtw.QLineEdit(self)) #string is automatically converted to QLabel
        form_layout.addRow('Item 2', qtw.QLineEdit(self))
        form_layout.addRow(qtw.QLabel('<b>This is label-only row</b>'))

        #----stretch-----

        stretch_layout = qtw.QHBoxLayout()
        layout.addLayout(stretch_layout)
        stretch_layout.addWidget(qtw.QLineEdit('Short'),1) # stretch factor 1
        stretch_layout.addWidget(qtw.QLineEdit('Long'),2)

        #-----------QTabWidget---------

        tab_widget = qtw.QTabWidget()
        layout.addWidget(tab_widget)

        #---moveable triangular tabs on the left

        # tab_widget = qtw.QTabWidget(
        #     movable = True,
        #     tabPosition = qtw.QTabWidget.TabPosition.West,
        #     tabShape = qtw.QTabWidget.TabShape.Triangular
        # )

        container = qtw.QWidget(self)
        grid_layout = qtw.QGridLayout()
        #layout.addLayout(grid_layout)
        container.setLayout(grid_layout)

        tab_widget.addTab(container, 'Tab the first')
        tab_widget.addTab(subwidget, 'Tab the second')

        #-----Group Box------
        groupbox = qtw.QGroupBox('Buttons',
                                 checkable = True,
                                 checked = True,
                                 alignment = qtc.Qt.AlignmentFlag.AlignLeft,
                                 #flat = True
                            )
        groupbox.setLayout(qtw.QHBoxLayout())
        groupbox.layout().addWidget(qtw.QPushButton('Ok'))
        groupbox.layout().addWidget(qtw.QPushButton('Cancel'))
        layout.addWidget(groupbox)

        #----------ipv4 validation input--------

        line_edit.setText('0.0.0.0')
        line_edit.setValidator(IPv4Validator())

        #--------SpinBox Validation------

        ratingbox = ChoiceSpinBox(
            ['bad', 'average', 'good', 'awesome'],
            self
        )
        sublayout.addWidget(ratingbox)



        self.show()



if __name__ == '__main__':
    app = qtw.QApplication(sys.argv)
    mw = MainWindow()
    sys.exit(app.exec())
