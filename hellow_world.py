from PyQt6 import QtWidgets

app = QtWidgets.QApplication([])

#creating first widget: visible components of GUI

window = QtWidgets.QWidget(windowTitle= 'Hello Qt')
window.show()

app.exec() #starts event loop

