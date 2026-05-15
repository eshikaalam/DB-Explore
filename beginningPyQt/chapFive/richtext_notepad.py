#148
import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow,
                QMessageBox, QTextEdit, QFileDialog, QInputDialog,
                QFontDialog, QColorDialog)

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon, QTextCursor, QColor, QAction

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.initializeUI()

    def initializeUI(self):
        """Set up the application's GUI."""
        self.setMinimumSize(400, 500)
        self.setWindowTitle("Rich Text Notepad GUI")

        self.setUpMainWindow()
        self.createActions()
        self.createMenu()
        self.show()
    
    def setUpMainWindow(self):

        self.text_edit = QTextEdit()
        self.text_edit.textChanged.connect(
            self.removeHighlights
        )
        self.setCentralWidget(self.text_edit)
    
    def createActions(self):

        self.new_act = QAction(
            QIcon(r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\apple.jpg"), "New"
        )
        self.new_act.setShortcut("Ctrl+N")
        self.new_act.triggered.connect(self.clearText)

        self.open_act = QAction(
            QIcon(r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\user.jpg"), "Open"
        )
        self.open_act.setShortcut("Ctrl+O")
        self.open_act.triggered.connect(self.openFile)

        self.save_act = QAction(
            QIcon(r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\watermelon.png"), "Save"
        )
        self.save_act.setShortcut("Ctrl+S")
        self.save_act.triggered.connect(self.saveToFile)

        self.quit_act = QAction(
            QIcon(r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\strawberry.jpg"), "Quit"
        )
        self.quit_act.setShortcut("Ctrl+Q")
        self.quit_act.triggered.connect(self.close)

       #------Create Actions for Edit Menu

        self.undo_act = QAction(
            QIcon(r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\bird.jpg"), "undo"
        )
        self.undo_act.setShortcut("Ctrl+Z")
        self.undo_act.triggered.connect(self.text_edit.undo)

        self.redo_act = QAction(
            QIcon(r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\aurora.jpg"), "redo"
        )
        self.redo_act.setShortcut("Ctrl+Shift+Z")
        self.redo_act.triggered.connect(self.text_edit.redo)

        self.cut_act = QAction(
            QIcon(r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\skyblue.jpg"), "cut"
        )
        self.cut_act.setShortcut("Ctrl+X")
        self.cut_act.triggered.connect(self.text_edit.cut)

        self.find_act = QAction(
            QIcon(r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\purple.jpg"), "Find All"
        )
        self.find_act.setShortcut("Ctrl+F")
        self.find_act.triggered.connect(self.searchText)

        #-----Create actions for Tools Menu

        self.font_act = QAction(
            QIcon(r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\apple.jpg"), "Font"
        )
        self.font_act.setShortcut("Ctrl+T")
        #self.font_act.triggered.connect(self.text_edit.chooseFont)

        self.color_act = QAction(
            QIcon(r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\aurora.jpg"), "Color"
        )
        self.color_act.setShortcut("Ctrl+Shift+C")
        #self.color_act.triggered.connect(self.text_edit.chooseFontColor)

        #-------Create Actions for Help Menu

        self.about_act = QAction("About")
        #self.about_act.triggered.connect(self.aboutDialog)
    

    def createMenu(self):

        self.menuBar().setNativeMenuBar(False)

        file_menu = self.menuBar().addMenu("File")
        file_menu.addAction(self.new_act)
        file_menu.addSeparator()
        file_menu.addAction(self.open_act)
        file_menu.addSeparator()
        file_menu.addAction(self.quit_act)

        #-----create Edit menu and add actions

        edit_menu = self.menuBar().addMenu("Edit")
        edit_menu.addAction(self.undo_act)
        edit_menu.addSeparator()
        edit_menu.addAction(self.cut_act)
        edit_menu.addSeparator()
        edit_menu.addAction(self.redo_act)
        edit_menu.addSeparator()
        edit_menu.addAction(self.find_act)

        #-----------Tools menu and add actions----

        tool_menu = self.menuBar().addMenu("Tools")
        tool_menu.addAction(self.font_act)
        tool_menu.addSeparator()
        tool_menu.addAction(self.color_act)
        
        #-----------Help menu and add actions----

        help_menu = self.menuBar().addMenu("Help")
        help_menu.addAction(self.about_act)

    def clearText(self):
        answer = QMessageBox.question(self, "Clear Text",
                                      "Do you want to clear the text?",
                                      QMessageBox.StandardButton.No|\
                                        QMessageBox.StandardButton.Yes,
                                        QMessageBox.StandardButton.Yes)
        
        if answer == QMessageBox.StandardButton.Yes:
            self.text_edit.clear()
    
    def openFile(self):
        """Open a text or html file and display its contents in the text edit field."""

        file_name, _ = QFileDialog.getOpenFileName(self, "Open File", "",
                                                   "HTML Files(*.html);;Text Files(*.txt)")
        
        if file_name:
            with open(file_name, "r") as f:
                notepad_text = f.read()
            self.text_edit.setText(notepad_text)
    
    def saveToFile(self):

        file_name, _ = QFileDialog.getSaveFileName(
            self, "Save file", "", 
            "HTML Files (*.html);;Text Files(*.txt)"
        )

        if file_name.endswith(".txt"):
            notepad_text = self.text_edit.toPlainText()
            with open(file_name, "w") as f:
                f.write(notepad_text)

        elif file_name.endswith(".html"):
            notepad_richtext = self.text_edit.toHtml()
            with open(file_name, "w") as f:
                f.write(notepad_richtext)
        
        else:
            QMessageBox.information(
                self, "Not Saved", "Text not saved.",
                QMessageBox.StandardButton.Ok
            )
    #searchText() slot for Edit Menu

    def searchText(self):

        find_text, ok = QInputDialog.getText(
            self, "Search Text", "Find:"
        ) #opens a small input dialog

        if ok: #Only continue if the user clicked OK
            extra_selections = [] #empty list

            self.text_edit.moveCursor(
                QTextCursor.MoveOperation.Start #move cursor to start
            )
            color = QColor(Qt.GlobalColor.yellow)


            while(self.text_edit.find(find_text)):
                selection = QTextEdit.ExtraSelection()
                selection.format.setBackground(color)

                selection_cursor = self.text_edit.textCursor()
                extra_selections.append(selection)
            
            self.text_edit.setExtraSelections(extra_selections)
        
    def removeHighlights(self):
        self.text_edit.setExtraSelections([])

        


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    sys.exit(app.exec())