
#sharing data between windows and class using custom signals

import sys
from PyQt6 import QtWidgets as qtw
from PyQt6 import QtGui  as qtg
from PyQt6 import QtCore as qtc
import csv


class MainWindow(qtw.QMainWindow):

    def __init__(self):
        super().__init__()

        self.setLayout(qtw.QVBoxLayout())


        window = qtw.QWidget(cursor=qtc.Qt.CursorShape.CrossCursor)
        window.setFixedSize(200,200)
        window.setWindowFlags(qtc.Qt.WindowType.Sheet|qtc.Qt.WindowType.Popup)

        self.show()

#Creating a model that can read and write CSV data

class CsvTableModel(qtc.QAbstractTableModel):

    def __init__(self, csv_file):
        super().__init__()
        self.filename = csv_file
        with open(self.filename) as fh:
            csvreader = csv.reader(fh)
            self._headers = next(csvreader) #first row as header row
            self._data = list(csvreader)
    
    def rowCount(self, parent):
        return len(self._data)
    
    def columnCount(self, parent):
        return len(self._headers)

    def data(self, index, role):
        if role == qtc.Qt.DisplayRole:
            return self._data[index.row()][index.column()]
    
    def headerData(self, section, orientation, role = ...):
        
        if (
            orientation == qtc.Qt.Horizontal and
            role == qtc.Qt.DisplayRole
        ):
            return self._headers[section]

        else:
            return super().headerData(section, orientation, role)
    
    def sort(self, column , order):
        self.layoutAboutToBeChanged.emit()
        self._data.sort(key=lambda x: x[column])

        if order == qtc.Qt.DescendingOrder:
            self._data.reverse()
        self.layoutChanged.emit()


    

if __name__ == '__main__':
    app = qtw.QApplication(sys.argv)
    mw = MainWindow()
    sys.exit(app.exec())


