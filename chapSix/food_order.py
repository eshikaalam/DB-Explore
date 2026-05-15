import sys
from PyQt6.QtWidgets import (QApplication, QWidget, QLabel,
QRadioButton, QGroupBox, QLineEdit, QTabWidget, QButtonGroup,
QHBoxLayout, QVBoxLayout,  QGridLayout, QPushButton)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap

#creating the style_sheet instance that holds all of the different style
style_sheet = """
        QWidget{
            background-color: #C92108;
        }
        QWidget#Tabs{
            background-color:  #FCEBCD;
            border-radius: 4px
        }
        QWidget#ImageBorder{
            background-color:  #FCF9F3;
            order-style: solid;
            border-radius: 4px;
            border-color: #FABB4C
        }
        QWidget#Side{
            background-color:  #EFD096;
            border-radius: 4px
        }
        QLabel{
            background-color: #EFD096;
            border-width: 2px;
            border-style: solid;
            border-radius: 4px;
            border-color: #EFD096
        }
        QLabel#Header{
            background-color: #EFD096;
            border-width: 2px;
            border-style: solid;
            border-radius: 4px;
            border-color: #EFD096;
            padding-left: 10px;
            color: #961A07
        }
        QLabel#ImageInfo{
            background-color: #FCF9F3;
            border-radius: 4px;
        }
        QGroupBox{
            background-color: #FCEBCD;
            color: #961A07
        }
        QRadioButton{
            background-color: #FCF9F3
        }
        QPushButton{
            background-color: #C92108;
            border-radius: 4px;
            padding: 6px;
            color: #FFFFFF
        }
        QPushButton:pressed{
            background-color: #C86354;
            border-radius: 4px;
            padding: 6px;
            color: #DFD8D7
        }
"""

class MainWindow(QWidget):

    def __init__(self):
        super().__init__()
        self.initializeUI()
    def initializeUI(self):
        """Set up the application's GUI."""
        self.setMinimumSize(700, 700)
        self.setWindowTitle("Food Order GUI")
        self.setUpMainWindow()
        self.show()

    def setUpMainWindow(self):
        self.tab_bar = QTabWidget(self)
        self.pizza_tab = QWidget()
        self.pizza_tab.setObjectName("Tabs")

        self.wings_tab = QWidget()
        self.tab_bar.setObjectName("Tabs")


        self.tab_bar.addTab(self.pizza_tab, "Pizza")
        self.tab_bar.addTab(self.wings_tab, "Wings")

        #call methods to create the pages
        self.pizzTab()
        self.wingsTab()

        #--------create side bar in the main window-------
        self.side_widget = QWidget()
        self.side_widget.setObjectName("Tabs")

        order_label = QLabel("YOUR ORDER")
        order_label.setObjectName("Header")

        items_box = QWidget()
        items_box.setObjectName("Side")

        pizza_label = QLabel("Pizze Type: ")
        self.display_pizza_label = QLabel("")
        toppings_label = QLabel("Toppings: ")
        self.display_toppings_label = QLabel("")
        extra_label = QLabel("Extra: ")
        self.display_wings_label = QLabel("")
        
        items_grid = QGridLayout()
        items_grid.addWidget(pizza_label, 0, 0,
            Qt.AlignmentFlag.AlignRight)
        items_grid.addWidget(self.display_pizza_label, 0, 1)

        items_grid.addWidget(toppings_label, 1, 0,
            Qt.AlignmentFlag.AlignRight)
        items_grid.addWidget(self.display_toppings_label,
            1, 1)
        items_grid.addWidget(extra_label, 2, 0,
            Qt.AlignmentFlag.AlignRight)
        items_grid.addWidget(self.display_wings_label, 2, 1)
        items_box.setLayout(items_grid)

        # Set main layout for side widget
        side_v_box = QVBoxLayout()
        side_v_box.addWidget(order_label)
        side_v_box.addWidget(items_box)
        side_v_box.addStretch()
        self.side_widget.setLayout(side_v_box)

        #create the layout for the main window
        main_h_box = QHBoxLayout()
        main_h_box.addWidget(self.tab_bar, 1)
        main_h_box.addWidget(self.side_widget)
        self.setLayout(main_h_box)
        
    
    #-----Profile Details page--------
    def profileDetailsTab(self):
        name_label = QLabel("Name")
        name_edit = QLineEdit()

        address_label = QLabel("Address")
        address_edit = QLineEdit()

        male_rb = QRadioButton("Male")
        female_rb = QRadioButton("Female")

        gender_h_box = QHBoxLayout()
        gender_h_box.addWidget(male_rb)
        gender_h_box.addWidget(female_rb)

        #groupbox to contain radio buttons
        gender_gb = QGroupBox("Gender")
        gender_gb.setLayout(gender_h_box)

        #add all widgets to the profile details page layout
        tab_v_box = QVBoxLayout()
        tab_v_box.addWidget(name_label)
        tab_v_box.addWidget(name_edit)
        tab_v_box.addStretch()
        tab_v_box.addWidget(address_label)
        tab_v_box.addWidget(address_edit)
        tab_v_box.addStretch()
        tab_v_box.addWidget(gender_gb)

        self.prof_details_tab.setLayout(tab_v_box)
    
    def pizzTab(self):
        tab_pizza_label = QLabel("BUILD YOUR OWN PIZZA")
        tab_pizza_label.setObjectName("Header")

        description_box = QWidget()
        description_box.setObjectName("ImageBorder")
        pizza_image_path = r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\pizza.jpg"
        pizza_image = self.loadImage(pizza_image_path)
        pizza_desc = QLabel()
        pizza_desc.setObjectName("ImageInfo")
        pizza_desc.setText(
        """<p>Build a custom pizza for you. Start with
        your favorite crust and add any toppings, plus
        the perfect amount of cheese and sauce.</p>""")
        pizza_desc.setWordWrap(True)
        pizza_desc.setContentsMargins(10, 10, 10, 10)

        pizza_h_box = QHBoxLayout()
        pizza_h_box.addWidget(pizza_image)
        pizza_h_box.addWidget(pizza_desc, 1)
        description_box.setLayout(pizza_h_box)

        crust_gbox = QGroupBox() #to group the widgets together
        crust_gbox.setTitle("CHOOSE YOUR CRUST")

        self.crust_group = QButtonGroup() #get information of  radio button is checked
        gb_v_box = QVBoxLayout()

        crust_list = ["Hand-Tossed", "Flat", "Stuffed"]
        # Create radio buttons for the different crusts and
        # add to layout
        for cr in crust_list:
            crust_rb = QRadioButton(cr)
            gb_v_box.addWidget(crust_rb)
            self.crust_group.addButton(crust_rb)
        crust_gbox.setLayout(gb_v_box)

        toppings_gbox = QGroupBox()
        toppings_gbox.setTitle("CHOOSE YOUR TOPPINGS")
        # Set up button group for toppings radio buttons
        self.toppings_group = QButtonGroup()
        gb_v_box = QVBoxLayout()
        toppings_list = ["Pepperoni", "Sausage", "Bacon",
        "Canadian Bacon", "Beef", "Pineapple",
        "Olive", "Tomato", "Green Pepper",
        "Mushroom", "Onion", "Spinach",
        "Cheese"]

        for top in toppings_list:
            toppings_rb = QRadioButton(top)
            gb_v_box.addWidget(toppings_rb)
            self.toppings_group.addButton(toppings_rb)
        self.toppings_group.setExclusive(False)
        toppings_gbox.setLayout(gb_v_box)

        add_to_order_button1 = QPushButton("Add To Order")
        add_to_order_button1.clicked.connect(
        self.displayPizzaInOrder)

        page1_v_box = QVBoxLayout()
        page1_v_box.addWidget(tab_pizza_label)
        page1_v_box.addWidget(description_box)
        page1_v_box.addWidget(crust_gbox)

        page1_v_box.addWidget(toppings_gbox)
        page1_v_box.addStretch()
        page1_v_box.addWidget(add_to_order_button1,
        alignment=Qt.AlignmentFlag.AlignRight)

        self.pizza_tab.setLayout(page1_v_box)



    def wingsTab(self):
        tab_wings_label = QLabel("TRY OUR AMAZING WINGS")
        tab_wings_label.setObjectName("Header")

        description_box = QWidget()
        description_box.setObjectName("ImageBorder")
         
        wings_image_path = r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\icecream.jpg"
        wings_image = self.loadImage(wings_image_path)
        wings_desc = QLabel()
        wings_desc.setObjectName("ImageInfo")
        wings_desc.setText(
"""<p>6 pieces of rich-tasting, white meat
chicken that will have you coming back for
more.</p>""")
        wings_desc.setWordWrap(True)
        wings_desc.setContentsMargins(10, 10, 10, 10)
        
        wings_h_box = QHBoxLayout()
        wings_h_box.addWidget(wings_image)
        wings_h_box.addWidget(wings_desc, 1)

        description_box.setLayout(wings_h_box)

        page2_v_box = QVBoxLayout()
        page2_v_box.addWidget(tab_wings_label)
        page2_v_box.addWidget(description_box)

        self.wings_tab.setLayout(page2_v_box)
    
    def displayPizzaInOrder(self):
        """Collect the text from the radio buttons that are
        checked on the pizza page. Display text in side
        widget."""
        if self.crust_group.checkedButton():
            text = self.crust_group.checkedButton().text()
            self.display_pizza_label.setText(text)
            toppings = self.collectToppingsInList()
            toppings_str = '\n'.join(toppings)
            self.display_toppings_label.setText(toppings_str)
            self.update()

    def loadImage(self, img_path):

        """Load and scale images"""

        aspect = Qt.AspectRatioMode.KeepAspectRatioByExpanding
        transform = Qt.TransformationMode.SmoothTransformation

        try:
            with open(img_path):
                image = QLabel(self)
                image.setObjectName("ImageInfo")
                pixmap = QPixmap(img_path)
                image.setPixmap(pixmap.scaled(image.size(), 
                aspect, transform))

                return image
        except FileNotFoundError as error:
            print(f"Image not found. Error: {error}")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyleSheet(style_sheet)
    window = MainWindow()
    sys.exit(app.exec())
