import sys
from PyQt6 import QtWidgets as qtw
from PyQt6 import QtCore as qtc
from PyQt6.QtGui import QColor, QPalette


class MainWindow(qtw.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Main Window")
        self.resize(850, 580)


        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor("white")) #QPalette.ColorRole.Window -> background color of the window
        self.setPalette(palette)
        self.setAutoFillBackground(True)

        # Central widget
        central_widget = qtw.QWidget()
        self.setCentralWidget(central_widget)
        main_layout = qtw.QVBoxLayout(central_widget)

        # Main horizontal splitter
        main_splitter = qtw.QSplitter(qtc.Qt.Orientation.Horizontal)
        main_splitter.setHandleWidth(1)
        main_splitter.setChildrenCollapsible(False) #divider can be dragged all the way, making a panel shrink or dissapear

        main_splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #D3D3D3;
                width: 2px;
            }
            QSplitter::handle:hover  { background-color: #888888; }
            QSplitter::handle:pressed { background-color: #333333; }
        """)

        # Left vertical splitter 
        left_splitter = qtw.QSplitter(qtc.Qt.Orientation.Vertical)
        left_splitter.setHandleWidth(1)
        left_splitter.setChildrenCollapsible(False)

        left_splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #D3D3D3;
                height: 6px;
            }
            QSplitter::handle:hover  { background-color: #888888; }
            QSplitter::handle:pressed { background-color: #333333; }
        """)

        # Upper part of left area 
        upper_widget = qtw.QWidget()
        upper_layout = qtw.QVBoxLayout(upper_widget)
        upper_layout.addWidget(qtw.QLabel("Upper Left widgets"))
        upper_layout.addWidget(qtw.QListWidget())         
        upper_layout.addStretch()

        #Lower part of left area  
        lower_widget = qtw.QWidget()
        lower_layout = qtw.QVBoxLayout(lower_widget)

        self.label = qtw.QLabel('Click "Change Text" to update')
        self.change_btn = qtw.QPushButton("Change Text")
        self.change_btn.clicked.connect(self.on_change)

        lower_layout.addWidget(self.label)
        lower_layout.addWidget(self.change_btn)
        lower_layout.addStretch()

        # Add 
        left_splitter.addWidget(upper_widget)
        left_splitter.addWidget(lower_widget)
        left_splitter.setSizes([220, 360])   

        # Right splitter

        right_splitter = qtw.QSplitter(qtc.Qt.Orientation.Vertical)
        right_splitter.setHandleWidth(1)
        right_splitter.setChildrenCollapsible(False)

        right_splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #D3D3D3;
                height: 6px;
            }
            QSplitter::handle:hover  { background-color: #888888; }
            QSplitter::handle:pressed { background-color: #333333; }
        """)

        right_container_up = qtw.QWidget()
        right_layout = qtw.QVBoxLayout(right_container_up)

        right_layout.addWidget(qtw.QLabel("Right panel"))
        right_layout.addWidget(qtw.QTextEdit("Write here"))
        right_layout.addStretch()
        
        #------------Right container bottom widget

        right_container_bottom = qtw.QWidget()
        right_layout_bottom = qtw.QVBoxLayout(right_container_bottom)

        right_layout_bottom.addWidget(qtw.QLabel("Right Panel bottom"))
        right_layout_bottom.addStretch()

        right_splitter.addWidget(right_container_up)
        right_splitter.addWidget(right_container_bottom)
        right_splitter.setSizes([220, 360])

        # Assemble main splitter
        main_splitter.addWidget(left_splitter)
        main_splitter.addWidget(right_splitter)

        # Initial horizontal split sizes
        main_splitter.setSizes([450, 650])

        main_layout.addWidget(main_splitter)

    def on_change(self):
        self.label.setText(f"Text changed!({self.sender().text()})")


if __name__ == '__main__':
    app = qtw.QApplication(sys.argv)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())