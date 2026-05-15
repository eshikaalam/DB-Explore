import sys
from PyQt6.QtWidgets import (QApplication, QWidget,
                             QTreeWidget, QTreeWidgetItem, QVBoxLayout)
from PyQt6.QtGui import QIcon

class MainWindow(QWidget):
    def __init__(self):
        """ Constructor for Empty Window Class """
        super().__init__()
        self.initializeUI()
    
    def initializeUI(self):
        """Set up the application's GUI."""
        self.setMinimumSize(500, 300)
        self.setWindowTitle("QTreeWidget Example")
        self.setUpMainWindow()
        self.show()
    
    def setUpMainWindow(self):

        tree_widget = QTreeWidget()
        tree_widget.setColumnCount(2)
        tree_widget.setHeaderLabels(["Fruit Type", "Description"])
        tree_widget.setColumnWidth(0, 160)

        #creating top level item, for passing tree_widget, it becomes a root item

        category_1 = QTreeWidgetItem(tree_widget, ["Apples", \
                                                   "Edible fruit produced by an apple tree"])

        #--------creating child items using list, for root item Apples----

        apple_list = [
            ["Braeburn", "Yellow with red stripes or blush", \
             r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\apple.jpg"],
             ["Empire", "Solid red", r"c:\PythonBootCamp\icons\smiley-shock.png"],
             ["Ginger Gold", "Green-Yellow", r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\cookie-bite.png"]
        ]

        for i in range(len(apple_list)):
            category_1_child = QTreeWidgetItem(
                apple_list[i][:2]
            )
            category_1_child.setIcon(0,
                                     QIcon(apple_list[i][2]))
            category_1.addChild(category_1_child)
        
        category_2 = QTreeWidgetItem(tree_widget,
        ["Oranges", "A type of citrus fruit"])

        orange_list = [
            ["Navel", "Sweet and slightly bitter", \
             r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\strawberry.jpg"],
             ["Blood Orange", "Solid red", r"c:\PythonBootCamp\icons\fire.png"],
             ["Clementine", "Green-Yellow", r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\ice-cream.png"]
        ]

        for i in range(len(apple_list)):
            category_2_child = QTreeWidgetItem(
                orange_list[i][:2]
            )
            category_2_child.setIcon(
                0, QIcon(orange_list[i][2])
            )
            category_2.addChild(category_2_child)
        

        main_v_box = QVBoxLayout()
        main_v_box.addWidget(tree_widget)
        self.setLayout(main_v_box)




if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    sys.exit(app.exec())