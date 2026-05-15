#sharing data between windows and class using custom signals

import sys
from PyQt6 import QtWidgets as qtw
from PyQt6 import QtGui  as qtg
from PyQt6 import QtCore as qtc



class FormWindow(qtw.QWidget):

    #-----defining a custom signal called submitted --------

    submitted = qtc.pyqtSignal([str], [int, str])


    def __init__(self):
        super().__init__()

        #main UI code written here

        self.setLayout(qtw.QVBoxLayout())

        self.edit = qtw.QLineEdit()
        self.submit = qtw.QPushButton('Submit', clicked=self.onSubmit)  #button-click signal is bound to a method called onSubmit

        self.layout().addWidget(self.edit)
        self.layout().addWidget(self.submit)
    
    def onSubmit(self):
        if self.edit.text().isdigit():
            text = self.edit.text()
            self.submitted[int, str].emit(int(text), text) #calling "submitted" signal's emit method, passing the content of edit of QLineEdit
        
        else:
            self.submitted[str].emit(self.edit.text())

        self.close()

class MainWindow(qtw.QMainWindow):

    def __init__(self):
        super().__init__()

        self.setLayout(qtw.QVBoxLayout())

        self.label = qtw.QLabel('Click "change button" to change the text')
        self.change = qtw.QPushButton("change", clicked = self.onChange)
        self.layout().addWidget(self.label)
        self.layout().addWidget(self.change)

        window = qtw.QWidget(cursor=qtc.Qt.CursorShape.CrossCursor)
        window.setFixedSize(200,200)
        window.setWindowFlags(qtc.Qt.WindowType.Sheet|qtc.Qt.WindowType.Popup)

        self.show()
    
    def onChange(self):
        self.formWindow = FormWindow()
        self.formWindow.submitted[str].connect(self.onSubmittedStr)
        self.formWindow.submitted[int, str].connect(self.onSubmittedIntStr)

        self.formWindow.show()
    
    @qtc.pyqtSlot(str) #it marks the function as a qtslot, makes sure only one string allowed.
    def onSubmittedStr(self, string):
        self.label.setText(string)

    
    @qtc.pyqtSlot(int, str)
    def onSubmittedIntStr(self, integer, string):
        text = f'The string {string} becomes the number {integer}'
        self.label.setText(text)
        



if __name__ == '__main__':
    app = qtw.QApplication(sys.argv)
    mw = MainWindow()
    sys.exit(app.exec())
