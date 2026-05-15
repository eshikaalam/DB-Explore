import sys
import os
import sqlite3
from PyQt6 import QtWidgets as qtw
from PyQt6.QtWidgets import (QApplication, QTreeWidget, QTreeWidgetItem,
                             QMessageBox, QTextEdit, QFileDialog, QInputDialog,
                             QTabWidget, QPushButton, QVBoxLayout, QHBoxLayout,
                             QLabel, QProgressBar)
from PyQt6 import QtCore as qtc
from PyQt6.QtCore import Qt, QRunnable, QThreadPool, pyqtSignal, QObject, pyqtSlot, QTimer
from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtGui import (QIcon, QTextCursor, QAction,
                         QSyntaxHighlighter, QTextCharFormat, QFont)
from PyQt6.QtCore import QRegularExpression, QSettings


class WorkerSignals(QObject):
    finished   = pyqtSignal(object)   
    error      = pyqtSignal(str)
  
    started    = pyqtSignal()
    done       = pyqtSignal()

#Runs any callable in the thread-pool. fn(*args, **kwargs): result is emitted via signals.finished. Any exception is emitted via signals.error

class DBWorker(QRunnable): 
    def __init__(self, fn, *args, **kwargs):
        super().__init__()
        self.fn      = fn
        self.args    = args
        self.kwargs  = kwargs
        self.signals = WorkerSignals()
        self.setAutoDelete(True)

    @pyqtSlot()
    def run(self):
        self.signals.started.emit()        
        try:
            result = self.fn(*self.args, **self.kwargs)
            self.signals.finished.emit(result)
        except Exception as e:
            self.signals.error.emit(str(e))
        finally:
            self.signals.done.emit()         


#SQL Syntax Highlighter

class SQLHighlighter(QSyntaxHighlighter):
    def __init__(self, document):
        super().__init__(document)
        self.rules = []

        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor("#569CD6"))
        keyword_format.setFontWeight(QFont.Weight.Bold)

        keywords = [
            'SELECT','INSERT','UPDATE','DELETE','FROM','WHERE','AND','OR',
            'NOT','IN','LIKE','BETWEEN','IS','NULL','JOIN','INNER','LEFT',
            'RIGHT','FULL','OUTER','ON','GROUP','BY','HAVING','ORDER',
            'ASC','DESC','LIMIT','OFFSET','VALUES','CREATE','TABLE',
            'VIEW','INDEX','DROP','ALTER','ADD','COLUMN','PRIMARY','KEY',
            'FOREIGN','REFERENCES','UNIQUE','CHECK','DEFAULT','AS',
            'DISTINCT','ALL','UNION','EXCEPT','INTERSECT','CASE','WHEN',
            'THEN','ELSE','END','CAST','EXISTS','WITH','RECURSIVE','TRUNCATE'
        ]
        for word in keywords:
            pattern = QRegularExpression(
                r'\b' + word + r'\b',
                QRegularExpression.PatternOption.CaseInsensitiveOption)
            self.rules.append((pattern, keyword_format))

        function_format = QTextCharFormat()
        function_format.setForeground(QColor("#F43B3B"))
        for f in ["COUNT","SUM","AVG","MIN","MAX","NOW","COALESCE","LENGTH","LOWER","UPPER"]:
            pattern = QRegularExpression(
                r'\b' + f + r'\b',
                QRegularExpression.PatternOption.CaseInsensitiveOption)
            self.rules.append((pattern, function_format))

        string_format = QTextCharFormat()
        string_format.setForeground(QColor("#B203BE"))
        self.rules.append((QRegularExpression(r"'[^']*'"),  string_format))
        self.rules.append((QRegularExpression(r'"[^"]*"'),  string_format))

        number_format = QTextCharFormat()
        number_format.setForeground(QColor("#CC5500"))
        self.rules.append((QRegularExpression(r'\b[0-9]+\b'), number_format))

        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("#6A9955"))
        comment_format.setFontItalic(True)
        self.rules.append((QRegularExpression(r'--[^\n]*'), comment_format))
        self.rules.append((QRegularExpression(r'#.*'),      comment_format))

    def highlightBlock(self, text):
        for pattern, fmt in self.rules:
            iterator = pattern.globalMatch(text)
            while iterator.hasNext():
                match = iterator.next()
                self.setFormat(match.capturedStart(), match.capturedLength(), fmt)


#Thread-pool status bar widget

class ThreadPoolStatusBar(qtw.QStatusBar):

    MAX_THREADS = 6          

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizeGripEnabled(True)

        #thread-pool widget
        container = qtw.QWidget()
        container.setFixedHeight(22)
        row = QHBoxLayout(container)
        row.setContentsMargins(4, 0, 8, 0)
        row.setSpacing(6)

       
        lbl = QLabel("ThreadPool:")
        lbl.setStyleSheet("color:#555; font-size:11px; font-weight:bold;")
        row.addWidget(lbl)
        self._count_label = QLabel("0 / 6")
        self._count_label.setFixedWidth(38)
        self._count_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self._count_label.setStyleSheet("color:#222; font-size:11px; font-family: monospace;")
        row.addWidget(self._count_label)

        # progress bar
        self._bar = QProgressBar()
        self._bar.setRange(0, self.MAX_THREADS)
        self._bar.setValue(0)
        self._bar.setTextVisible(False)
        self._bar.setFixedWidth(100)
        self._bar.setFixedHeight(12)
        self._bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #b0b0b0;
                border-radius: 3px;
                background-color: #e8e8e8;
            }
            QProgressBar::chunk {
                border-radius: 3px;
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4CAF50, stop:1 #8BC34A
                );
            }
        """)
        row.addWidget(self._bar)

        self._status_dot = QLabel("●")
        self._status_dot.setStyleSheet("color:#b0b0b0; font-size:13px;")
        row.addWidget(self._status_dot)

        self._status_text = QLabel("Idle")
        self._status_text.setFixedWidth(48)
        self._status_text.setStyleSheet("color:#888; font-size:11px;")
        row.addWidget(self._status_text)

        self.addPermanentWidget(container)

     
        self._timer = QTimer(self)
        self._timer.setInterval(250)
        self._timer.timeout.connect(self._update_display)
        self._timer.start()

      
        self._active = 0

  
    def _update_display(self):
        pool   = QThreadPool.globalInstance()
        active = pool.activeThreadCount()
        maxi   = self.MAX_THREADS

        self._active = active
        self._count_label.setText(f"{active} / {maxi}")
        self._bar.setValue(active)

        if active == 0:
            self._status_dot.setStyleSheet("color:#b0b0b0; font-size:13px;")
            self._status_text.setStyleSheet("color:#888; font-size:11px;")
            self._status_text.setText("Idle")
            self._bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid #b0b0b0;
                    border-radius: 3px;
                    background-color: #e8e8e8;
                }
                QProgressBar::chunk {
                    border-radius: 3px;
                    background: qlineargradient(
                        x1:0, y1:0, x2:1, y2:0,
                        stop:0 #4CAF50, stop:1 #8BC34A
                    );
                }
            """)
        elif active >= maxi:
            self._status_dot.setStyleSheet("color:#FF8C00; font-size:13px;")
            self._status_text.setStyleSheet("color:#FF8C00; font-size:11px; font-weight:bold;")
            self._status_text.setText("Busy")
            self._bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid #b0b0b0;
                    border-radius: 3px;
                    background-color: #e8e8e8;
                }
                QProgressBar::chunk {
                    border-radius: 3px;
                    background: qlineargradient(
                        x1:0, y1:0, x2:1, y2:0,
                        stop:0 #FF8C00, stop:1 #FFA500
                    );
                }
            """)
        else:
          
            self._status_dot.setStyleSheet("color:#2e7d32; font-size:13px;")
            self._status_text.setStyleSheet("color:#2e7d32; font-size:11px; font-weight:bold;")
            self._status_text.setText("Running")
            self._bar.setStyleSheet("""
                QProgressBar {
                    border: 1px solid #b0b0b0;
                    border-radius: 3px;
                    background-color: #e8e8e8;
                }
                QProgressBar::chunk {
                    border-radius: 3px;
                    background: qlineargradient(
                        x1:0, y1:0, x2:1, y2:0,
                        stop:0 #4CAF50, stop:1 #8BC34A
                    );
                }
            """)

class MainWindow(qtw.QMainWindow):
    def __init__(self):
        super().__init__()

        # Thread pool is reused for every background task
        self.thread_pool = QThreadPool.globalInstance()
        self.thread_pool.setMaxThreadCount(6)

        self.settings = QSettings("SQLClient", "WorksheetTabs")
        self.setWindowTitle("SQL Client")
        self.resize(1000, 650)

        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor("white"))
        self.setPalette(palette)
        self.setAutoFillBackground(True)

        #replace the default status bar with our custom one 
        self._thread_status_bar = ThreadPoolStatusBar(self)
        self.setStatusBar(self._thread_status_bar)

        self.load_icons()
        self.toolbarAction()
        self.setUpMainWindow()
        self.createActions()
        self.createMenu()
        self.restore_tabs()

        self.delete_output_act.triggered.connect(
            lambda: self.data_output_table.setRowCount(0))
        self.copy_output_act.triggered.connect(self.copy_output)
        self.save_output_act.triggered.connect(self.save_output)
        self.search_output_act.triggered.connect(self.search_output)
        self.download_output_act.triggered.connect(self.save_output)

    # helper(wrap every DBWorker so the status bar tracks it)
    def _start_worker(self, worker: DBWorker):
        """
        Connect the worker's started/done signals to the status bar, then
        submit it to the thread pool.  Use this instead of
        self.thread_pool.start(worker) everywhere.
        """
        worker.signals.started.connect(self._thread_status_bar._update_display)
        worker.signals.done.connect(self._thread_status_bar._update_display)
        self.thread_pool.start(worker)

    #ACTIONS 

    def copy_output(self):
        selected = self.data_output_table.selectedItems()
        if not selected:
            return
        QApplication.clipboard().setText("\t".join(i.text() for i in selected))

    def save_output(self):
        file_name, _ = QFileDialog.getSaveFileName(
            self, "Save CSV", "", "CSV Files (*.csv)")
        if not file_name:
            return
        with open(file_name, "w", encoding="utf-8") as f:
            for row in range(self.data_output_table.rowCount()):
                row_data = []
                for col in range(self.data_output_table.columnCount()):
                    item = self.data_output_table.item(row, col)
                    row_data.append(item.text() if item else "")
                f.write(",".join(row_data) + "\n")

    def search_output(self):
        text, ok = QInputDialog.getText(self, "Search", "Enter value:")
        if not ok or not text:
            return
        for row in range(self.data_output_table.rowCount()):
            for col in range(self.data_output_table.columnCount()):
                item = self.data_output_table.item(row, col)
                if item and text.lower() in item.text().lower():
                    item.setBackground(QColor("yellow"))

    #ICONS 

    def load_icons(self):
        self.icons = {
            "oracle":   QIcon("C:/PythonBootCamp/icons/fire.png"),
            "postgres": QIcon("C:/PythonBootCamp/icons/paper-lantern-red.png"),
            "mysql":    QIcon(r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\ice-cream.png"),
            "sqlite":   QIcon("C:/PythonBootCamp/icons/animal-penguin.png"),
            "CSV":      QIcon(r"c:\PythonBootCamp\icons\application-export.png"),
            "folder":   QIcon("C:/PythonBootCamp/icons/folder-horizontal.png"),
            "table":    QIcon("C:/PythonBootCamp/icons/table.png"),
            "view":     QIcon("C:/PythonBootCamp/icons/eye.png"),
            "column":   QIcon("C:/PythonBootCamp/icons/column.png"),
            "key":      QIcon("C:/PythonBootCamp/icons/key.png"),
        }

    def get_icon(self, name):
        return self.icons.get(name)

    #2-column tree item
    def make_tree_item(self, parent, name, type_label, icon_name=None):
        item = QTreeWidgetItem(parent)
        item.setText(0, name)
        item.setText(1, type_label)
        if icon_name:
            icon = self.get_icon(icon_name)
            if icon:
                item.setIcon(0, icon)
        item.setForeground(1, QColor("#888888"))
        return item

    #TOOLBAR ACTIONS 

    def toolbarAction(self):
        self.file_act         = QAction(QIcon(r"c:\PythonBootCamp\icons\file_new.png"), "File",    self)
        self.cancel_act       = QAction(QIcon(r"c:\PythonBootCamp\icons\cancel.png"),   "Cancel",  self)
        self.execute_tool_act = QAction(QIcon(r"c:\PythonBootCamp\icons\play.png"),     "Execute", self)
        self.execute_tool_act.triggered.connect(self.execute_query)
        self.limit_act        = QAction(QIcon(r"c:\PythonBootCamp\icons\limit.png"),    "Limit",   self)

    def createActions(self):
        self.new_act = QAction(QIcon(r"c:\PythonBootCamp\icons\file_new.png"), "New")
        self.new_act.setShortcut("Ctrl+N")
        self.new_act.triggered.connect(self.create_new_worksheet)

        self.open_act = QAction(QIcon(r"c:\PythonBootCamp\icons\open_file.png"), "Open")
        self.open_act.setShortcut("Ctrl+O")
        self.open_act.triggered.connect(self.openFile)

        self.save_act = QAction(QIcon(r"c:\PythonBootCamp\icons\save.jpg"), "Save")
        self.save_act.setShortcut("Ctrl+S")
        self.save_act.triggered.connect(self.saveToFile)

        self.quit_act = QAction(QIcon(r"c:\PythonBootCamp\icons\safe.png"), "Quit")
        self.quit_act.setShortcut("Ctrl+Q")
        self.quit_act.triggered.connect(self.close)

        self.query_tool_act       = QAction(QIcon(r"C:\PythonBootCamp\PracticeProjects\beginningPyQt\images\user.jpg"), "Query Tool")
        self.refresh_explorer_act = QAction(QIcon(r"c:\PythonBootCamp\icons\bell.png"),   "Refresh Explorer")
        self.delete_act           = QAction(QIcon(r"c:\PythonBootCamp\icons\delete.png"), "Delete/Drop")

        self.execute_query_act = QAction(QIcon(r"c:\PythonBootCamp\icons\play.png"), "Execute Query")
        self.execute_query_act.setShortcut("F5")
        self.execute_query_act.triggered.connect(self.execute_query)

        self.undo_act = QAction(QIcon(r"c:\PythonBootCamp\icons\undo.png"), "Undo")
        self.undo_act.setShortcut("Ctrl+Z")
        self.undo_act.triggered.connect(self.query_editor.undo)

        self.redo_act = QAction(QIcon(r"c:\PythonBootCamp\icons\redo.png"), "Redo")
        self.redo_act.setShortcut("Ctrl+Y")
        self.redo_act.triggered.connect(self.query_editor.redo)

        self.cut_act = QAction(QIcon(r"c:\PythonBootCamp\icons\umbrella.png"), "Cut")
        self.cut_act.setShortcut("Ctrl+X")
        self.cut_act.triggered.connect(self.query_editor.cut)

        self.copy_act = QAction(QIcon(r"c:\PythonBootCamp\icons\copy.png"), "Copy")
        self.copy_act.setShortcut("Ctrl+C")
        self.copy_act.triggered.connect(self.query_editor.copy)

        self.paste_act = QAction(QIcon(r"c:\PythonBootCamp\icons\paste.png"), "Paste")
        self.paste_act.setShortcut("Ctrl+V")
        self.paste_act.triggered.connect(self.query_editor.paste)

        self.select_all_act = QAction(QIcon(r"c:\PythonBootCamp\icons\select_all.png"), "Select All")
        self.select_all_act.setShortcut("Ctrl+A")
        self.select_all_act.triggered.connect(self.query_editor.selectAll)

        self.clear_all_act = QAction(QIcon(r"c:\PythonBootCamp\icons\umbrella.png"), "Clear All")
        self.clear_all_act.setShortcut("Ctrl+Shift+Delete")
        self.clear_all_act.triggered.connect(self.query_editor.clear)

        self.format_sql_act      = QAction(QIcon(r"c:\PythonBootCamp\icons\umbrella.png"),  "Format SQL")
        self.go_to_line_act      = QAction(QIcon(r"c:\PythonBootCamp\icons\umbrella.png"),  "Go To Line")
        self.comment_block_act   = QAction(QIcon(r"c:\PythonBootCamp\icons\umbrella.png"),  "Comment Block")
        self.uncomment_block_act = QAction(QIcon(r"c:\PythonBootCamp\icons\umbrella.png"),  "Uncomment Block")
        self.upper_case_act      = QAction(QIcon(r"c:\PythonBootCamp\icons\uppercase.png"), "Upper Case")
        self.lower_case_act      = QAction(QIcon(r"c:\PythonBootCamp\icons\lowercase.png"), "Lower Case")
        self.initial_caps_act    = QAction("Initial Caps")

    #MAIN WINDOW SETUP 

    def setUpMainWindow(self):
        central_widget = qtw.QWidget()
        self.setCentralWidget(central_widget)
        main_layout = qtw.QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        main_splitter = qtw.QSplitter(qtc.Qt.Orientation.Horizontal)
        main_splitter.setHandleWidth(1)
        main_splitter.setChildrenCollapsible(False)
        main_splitter.setStyleSheet("""
            QSplitter::handle { background-color: #D3D3D3; width: 2px; }
            QSplitter::handle:hover { background-color: #888888; }
        """)

        #Left splitter 
        left_splitter = qtw.QSplitter(qtc.Qt.Orientation.Vertical)
        left_splitter.setHandleWidth(1)
        left_splitter.setChildrenCollapsible(False)
        left_splitter.setStyleSheet("""
            QSplitter::handle { background-color: #D3D3D3; height: 6px; }
            QSplitter::handle:hover { background-color: #888888; }
        """)
        self.left_splitter_ref = left_splitter

        #Object Explorer
        self.upper_tree_widget = QTreeWidget()
        self.upper_tree_widget.setColumnCount(1)
        self.upper_tree_widget.setHeaderLabel("Object Explorer")
        self.upper_tree_widget.setColumnWidth(0, 190)
        self.upper_tree_widget.setIconSize(qtc.QSize(20, 20))
        self.upper_tree_widget.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.upper_tree_widget.customContextMenuRequested.connect(self.open_tree_menu)
        self.upper_tree_widget.itemExpanded.connect(self.handle_item_expanded)
        self.upper_tree_widget.itemClicked.connect(self.on_tree_item_clicked)

        self.load_tree()

        #Legacy flat table
        self.bottom_left_widget = qtw.QTableWidget()
        self.bottom_left_widget.setColumnCount(2)
        self.bottom_left_widget.setHorizontalHeaderLabels(["Name", "Type"])
        self.bottom_left_widget.horizontalHeader().setStretchLastSection(True)
        self.bottom_left_widget.setEditTriggers(qtw.QAbstractItemView.EditTrigger.NoEditTriggers)
        self.bottom_left_widget.setSelectionMode(qtw.QAbstractItemView.SelectionMode.SingleSelection)
        self.bottom_left_widget.setShowGrid(True)
        self.bottom_left_widget.setAlternatingRowColors(True)
        self.bottom_left_widget.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.bottom_left_widget.customContextMenuRequested.connect(self.open_table_menu)
        self.bottom_left_widget.setSelectionBehavior(qtw.QAbstractItemView.SelectionBehavior.SelectRows)
        self.bottom_left_widget.hide()

        # 2-column tree
        self.bottom_left_tree = QTreeWidget()
        self.bottom_left_tree.setColumnCount(2)
        self.bottom_left_tree.setHeaderLabels(["Name", "Type"])
        self.bottom_left_tree.setIconSize(qtc.QSize(18, 18))
        self.bottom_left_tree.setAlternatingRowColors(True)
        self.bottom_left_tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.bottom_left_tree.customContextMenuRequested.connect(self.open_bottom_tree_menu)
        self.bottom_left_tree.header().setDefaultSectionSize(160)
        self.bottom_left_tree.header().setStretchLastSection(True)
        self.bottom_left_tree.setStyleSheet("""
            QTreeWidget::item { padding: 2px; }
            QHeaderView::section {
                background-color: #f0f0f0;
                border: 1px solid #d0d0d0;
                padding: 4px;
                font-weight: bold;
            }
        """)

        bottom_left_container = qtw.QWidget()
        bottom_left_layout    = qtw.QVBoxLayout(bottom_left_container)
        bottom_left_layout.setContentsMargins(0, 0, 0, 0)
        bottom_left_layout.setSpacing(0)
        bottom_left_layout.addWidget(self.bottom_left_widget)
        bottom_left_layout.addWidget(self.bottom_left_tree)

        left_splitter.addWidget(self.upper_tree_widget)
        left_splitter.addWidget(bottom_left_container)
        left_splitter.setSizes([320, 280])

        #  Right splitter 
        right_splitter = qtw.QSplitter(qtc.Qt.Orientation.Vertical)
        right_splitter.setHandleWidth(3)
        right_splitter.setChildrenCollapsible(False)
        right_splitter.setStyleSheet("""
            QSplitter::handle { background-color: #D3D3D3; }
            QSplitter::handle:hover { background-color: #888888; }
        """)

        right_container_up = qtw.QWidget()
        right_layout = qtw.QVBoxLayout(right_container_up)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        self.path_dropdown = qtw.QComboBox()
        self.path_dropdown.setEditable(False)
        self.path_dropdown.setStyleSheet("""
            QComboBox {
                background-color: #f0f0f0;
                padding: 6px;
                border: 1px solid #c0c0c0;
                font-size: 13px;
                color: #333;
            }
        """)
        right_layout.addWidget(self.path_dropdown)

        self.active_db_path  = None
        self.connection_path = {}
        self.path_dropdown.currentTextChanged.connect(self.on_path_selected)

        self.right_toolbar = qtw.QToolBar("Object Toolbar")
        self.right_toolbar.setIconSize(qtc.QSize(22, 22))
        self.right_toolbar.setMovable(False)
        self.right_toolbar.setFloatable(False)
        self.right_toolbar.setStyleSheet("""
            QToolBar { border-bottom: 1px solid #c0c0c0; background-color: #f8f8f8; padding: 3px; }
        """)
        self.right_toolbar.addAction(self.file_act)
        self.right_toolbar.addAction(self.cancel_act)
        self.right_toolbar.addSeparator()
        self.right_toolbar.addAction(self.execute_tool_act)
        self.right_toolbar.addSeparator()
        self.right_toolbar.addAction(self.limit_act)
        right_layout.addWidget(self.right_toolbar)

        self.query_tabs = QTabWidget()
        self.query_tabs.setDocumentMode(True)
        self.query_tabs.setTabsClosable(True)
        self.query_tabs.setMovable(True)
        self.query_tabs.tabCloseRequested.connect(self.close_tab)

        self.query_editor = qtw.QTextEdit()
        self.query_editor.setPlaceholderText("Write your SQL query")
        self.query_tabs.addTab(self.query_editor, "Worksheet 1")
        self.highlighter = SQLHighlighter(self.query_editor.document())

        new_button = QPushButton("New")
        new_button.clicked.connect(self.create_new_worksheet)
        self.query_tabs.setCornerWidget(new_button, Qt.Corner.TopRightCorner)

        self.query_tabs.setStyleSheet("""
            QTabBar::tab { background: #808088; color: white; padding: 8px 14px; }
            QTabBar::tab:selected { background: #B0B0B0; color: white; font-weight: bold; border: 1px solid gray; }
        """)
        right_layout.addWidget(self.query_tabs)

        right_container_bottom = qtw.QWidget()
        right_layout_bottom = qtw.QVBoxLayout(right_container_bottom)
        right_layout_bottom.setContentsMargins(0, 0, 0, 0)
        right_layout_bottom.setSpacing(0)

        self.output_tabs = QTabWidget()

        data_output_container = qtw.QWidget()
        data_layout = qtw.QVBoxLayout(data_output_container)
        data_layout.setContentsMargins(0, 0, 0, 0)
        data_layout.setSpacing(0)

        self.output_toolbar = qtw.QToolBar()
        self.output_toolbar.setIconSize(qtc.QSize(18, 18))

        self.delete_output_act = QAction(QIcon("c:/PythonBootCamp/icons/delete.png"), "Delete", self)
        self.save_output_act = QAction(QIcon("c:/PythonBootCamp/icons/save.jpg"), "Save", self)
        self.copy_output_act = QAction(QIcon("c:/PythonBootCamp/icons/copy.png"), "Copy", self)
        self.search_output_act= QAction(QIcon("c:/PythonBootCamp/icons/search.png"), "Search", self)
        self.download_output_act = QAction(QIcon("c:/PythonBootCamp/icons/arrow-stop-270.png"), "Download", self)

        self.output_toolbar.addAction(self.delete_output_act)
        self.output_toolbar.addAction(self.save_output_act)
        self.output_toolbar.addSeparator()
        self.output_toolbar.addAction(self.copy_output_act)
        self.output_toolbar.addAction(self.search_output_act)
        self.output_toolbar.addSeparator()
        self.output_toolbar.addAction(self.download_output_act)

        self.data_output_table = qtw.QTableWidget()
        data_layout.addWidget(self.output_toolbar)
        data_layout.addWidget(self.data_output_table)
        self.output_tabs.addTab(data_output_container, "Data Output")

        self.messages_box = qtw.QTextEdit()
        self.messages_box.setReadOnly(True)
        self.output_tabs.addTab(self.messages_box, "Messages")

        self.notifications_box = qtw.QTextEdit()
        self.notifications_box.setReadOnly(True)
        self.output_tabs.addTab(self.notifications_box, "Notifications")

        self.processes_table = qtw.QTableWidget()
        self.processes_table.setColumnCount(3)
        self.processes_table.setHorizontalHeaderLabels(["PID", "Query", "Status"])
        self.output_tabs.addTab(self.processes_table, "Processes")

        self.explain_box = qtw.QTextEdit()
        self.explain_box.setReadOnly(True)
        self.output_tabs.addTab(self.explain_box, "Explain")

        right_layout_bottom.addWidget(self.output_tabs)

        right_splitter.addWidget(right_container_up)
        right_splitter.addWidget(right_container_bottom)
        right_splitter.setSizes([420, 260])

        main_splitter.addWidget(left_splitter)
        main_splitter.addWidget(right_splitter)
        main_splitter.setSizes([420, 720])

        main_layout.addWidget(main_splitter)

    #MENU 

    def createMenu(self):
        self.menuBar().setNativeMenuBar(False)

        file_menu = self.menuBar().addMenu("File")
        file_menu.addAction(self.new_act)
        file_menu.addSeparator()
        file_menu.addAction(self.open_act)
        file_menu.addSeparator()
        file_menu.addAction(self.save_act)
        file_menu.addSeparator()
        file_menu.addAction(self.quit_act)

        self.menuBar().setStyleSheet("""
            QMenuBar { background-color: #D3D3D3; }
            QMenuBar::item { background: transparent; padding: 5px 10px; }
            QMenuBar::item:selected { background: #B0B0B0; }
            QMenuBar::item:pressed { background: #909090; }
        """)

        object_menu = self.menuBar().addMenu("Object")
        self.create_menu = qtw.QMenu("Create", self)
        self.create_table_act = QAction(QIcon(r"c:\PythonBootCamp\icons\table.png"), "Table", self)
        self.create_view_act  = QAction(QIcon(r"c:\PythonBootCamp\icons\eye.png"),   "View",  self)
        self.create_menu.addAction(self.create_table_act)
        self.create_menu.addAction(self.create_view_act)
        self.create_table_act.triggered.connect(self.create_table)
        self.create_view_act.triggered.connect(self.create_view)
        object_menu.addMenu(self.create_menu)
        object_menu.addSeparator()
        object_menu.addAction(self.query_tool_act)
        object_menu.addSeparator()
        object_menu.addAction(self.refresh_explorer_act)
        object_menu.addSeparator()
        object_menu.addAction(self.delete_act)

        edit_menu = self.menuBar().addMenu("Edit")
        edit_menu.addAction(self.undo_act)
        edit_menu.addAction(self.redo_act)
        edit_menu.addSeparator()
        edit_menu.addAction(self.cut_act)
        edit_menu.addAction(self.copy_act)
        edit_menu.addAction(self.paste_act)
        edit_menu.addSeparator()
        edit_menu.addAction(self.select_all_act)
        edit_menu.addAction(self.clear_all_act)
        edit_menu.addSeparator()
        edit_menu.addAction(self.format_sql_act)
        edit_menu.addSeparator()
        edit_menu.addAction(self.go_to_line_act)
        edit_menu.addSeparator()
        edit_menu.addAction(self.comment_block_act)
        edit_menu.addAction(self.uncomment_block_act)
        edit_menu.addSeparator()
        edit_menu.addAction(self.upper_case_act)
        edit_menu.addAction(self.lower_case_act)
        edit_menu.addAction(self.initial_caps_act)

        self.menuBar().addMenu("Actions")
        self.menuBar().addMenu("Tools")
        self.menuBar().addMenu("Window")
        self.menuBar().addMenu("Help")

        toolbar = self.addToolBar("SQL Tools")
        toolbar.setMovable(False)
        toolbar.addAction(self.execute_query_act)

    #THREAD: Load tree 

    def load_tree(self):
        worker = DBWorker(self._fetch_tree_data)
        worker.signals.finished.connect(self._populate_tree)
        worker.signals.error.connect(
            lambda e: QMessageBox.warning(self, "Tree Error", e))
        self._start_worker(worker)

    def _fetch_tree_data(self):
        """Run in background thread – returns plain data, no Qt widgets."""
        import json
        self._clean_invalid_postgres_connections_sync()

        conn   = sqlite3.connect(r"C:\PythonBootCamp\PracticeProjects\hierarchy.db")
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM usf_connection_types")
        types  = cursor.fetchall()

        tree_data = []
        for type_id, type_name in types:
            name = type_name.lower()
            if   "oracle"     in name: icon_name = "oracle"
            elif "postgres"   in name: icon_name = "postgres"
            elif "mysql"      in name: icon_name = "mysql"
            elif "sqlite"     in name: icon_name = "sqlite"
            elif "servicenow" in name: icon_name = "mysql"
            elif "csv"        in name: icon_name = "CSV"
            else:                      icon_name = "sqlite"

            db_type = "postgres" if "postgres" in name else "sqlite"

            cursor.execute("""
                SELECT id, name FROM usf_connection_groups WHERE connection_type_id = ?
            """, (type_id,))
            groups = cursor.fetchall()

            groups_data = []
            for group_id, group_name in groups:
                cursor.execute("""
                    SELECT id, name, db_path FROM usf_connections WHERE connection_group_id = ?
                """, (group_id,))
                connections = cursor.fetchall()

                conns_data = []
                for conn_id, conn_name, db_path in connections:
                    if db_type == "postgres":
                        try:
                            if not db_path or not db_path.strip().startswith("{"):
                                continue
                            conn_info = json.loads(db_path)
                            if not all(k in conn_info for k in ["host","port","user","password"]):
                                continue
                            conns_data.append({
                                "name": conn_name, "db_type": "postgres",
                                "conn_info": conn_info
                            })
                        except Exception:
                            pass
                    else:
                        conns_data.append({
                            "id": conn_id, "name": conn_name,
                            "db_type": "sqlite", "path": db_path
                        })

                groups_data.append({
                    "id": group_id, "name": group_name, "connections": conns_data
                })

            tree_data.append({
                "id": type_id, "name": type_name,
                "icon": icon_name, "db_type": db_type,
                "groups": groups_data
            })

        conn.close()
        return tree_data

    def _populate_tree(self, tree_data): #Called on the main thread with plain data – builds Qt items
        self.upper_tree_widget.clear()

        for srv in tree_data:
            root_item = QTreeWidgetItem(self.upper_tree_widget)
            root_item.setText(0, srv["name"])
            root_item.setIcon(0, self.get_icon(srv["icon"]))
            root_item.setData(0, Qt.ItemDataRole.UserRole, {
                "type": "server", "id": srv["id"],
                "name": srv["name"], "icon": srv["icon"]
            })

            for grp in srv["groups"]:
                group_item = QTreeWidgetItem(root_item)
                group_item.setText(0, grp["name"])
                group_item.setIcon(0, self.get_icon("folder"))
                group_item.setData(0, Qt.ItemDataRole.UserRole, {
                    "type": "group", "id": grp["id"],
                    "db_type": srv["db_type"], "icon": srv["icon"]
                })

                for c in grp["connections"]:
                    conn_item = QTreeWidgetItem(group_item)
                    conn_item.setText(0, c["name"])
                    conn_item.setIcon(0, self.get_icon(srv["icon"]))

                    if c["db_type"] == "postgres":
                        ci = c["conn_info"]
                        conn_item.setData(0, Qt.ItemDataRole.UserRole, {
                            "type": "connection", "db_type": "postgres",
                            "name": c["name"], "short_name": c["name"][:10],
                            "database": ci.get("dbname", "postgres"),
                            "connection": {
                                "host":     ci.get("host"),
                                "port":     ci.get("port"),
                                "user":     ci.get("user"),
                                "password": ci.get("password"),
                                "sslmode":  "require"
                            }
                        })
                        conn_item.addChild(QTreeWidgetItem())
                    else:
                        conn_item.setData(0, Qt.ItemDataRole.UserRole, {
                            "type": "connection", "id": c["id"],
                            "db_type": "sqlite", "path": c["path"]
                        })

        self.upper_tree_widget.setExpandsOnDoubleClick(True)
        self.upper_tree_widget.setItemsExpandable(True)

    #Clean invalid Postgres (sync helper) 

    def _clean_invalid_postgres_connections_sync(self):
        """Called from background thread – no Qt widgets touched."""
        import json
        conn   = sqlite3.connect(r"C:\PythonBootCamp\PracticeProjects\hierarchy.db")
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT id, name, db_path FROM usf_connections WHERE connection_type = 'postgres'")
            for conn_id, name, db_path in cursor.fetchall():
                try:
                    if not db_path or not db_path.strip().startswith("{"):
                        raise ValueError()
                    parsed = json.loads(db_path)
                    if not {"host","port","user","password","dbname"}.issubset(parsed.keys()):
                        raise ValueError()
                except Exception:
                    cursor.execute("DELETE FROM usf_connections WHERE id = ?", (conn_id,))
            conn.commit()
        except Exception:
            pass
        conn.close()

    #THREAD Postgres database list

    def load_postgres_databases(self, item):
        item.takeChildren()
        data      = item.data(0, Qt.ItemDataRole.UserRole)
        conn_info = data["connection"]

        worker = DBWorker(self._fetch_postgres_databases, conn_info)
        worker.signals.finished.connect(
            lambda db_names: self._populate_postgres_databases(item, db_names, conn_info))
        worker.signals.error.connect(
            lambda e: QMessageBox.warning(self, "PostgreSQL Error", e))
        self._start_worker(worker)

    def _fetch_postgres_databases(self, conn_info):
        import psycopg2
        conn = psycopg2.connect(
            host=conn_info["host"], port=conn_info["port"],
            user=conn_info["user"], password=conn_info["password"],
            dbname="test_database", sslmode=conn_info.get("sslmode","require"))
        cursor = conn.cursor()
        cursor.execute(
            "SELECT datname FROM pg_database WHERE datistemplate=false ORDER BY datname;")
        names = [r[0] for r in cursor.fetchall()]
        conn.close()
        return names

    def _populate_postgres_databases(self, parent_item, db_names, conn_info):
        for db_name in db_names:
            db_item = QTreeWidgetItem(parent_item)
            db_item.setText(0, db_name)
            db_item.setData(0, Qt.ItemDataRole.UserRole, {
                "type": "database", "db_name": db_name,
                "db_type": "postgres", "connection": conn_info
            })

    def handle_item_expanded(self, item):
        data = item.data(0, Qt.ItemDataRole.UserRole)
        if not isinstance(data, dict):
            return
        if data.get("db_type") == "postgres" and data.get("type") == "connection":
            self.load_postgres_databases(item)

    def on_tree_item_clicked(self, item, column):
        data = item.data(0, Qt.ItemDataRole.UserRole)
        if not isinstance(data, dict):
            return
        node_type = data.get("type")
        db_type   = data.get("db_type")

        if node_type == "connection" and db_type == "sqlite":
            path    = self.build_breadcrumb_path(item)
            db_path = data["path"]
            self.connection_path[path] = db_path
            if self.path_dropdown.findText(path) == -1:
                self.path_dropdown.addItem(path)
            self.path_dropdown.setCurrentText(path)
            self.load_sqlite_objects_bottom(db_path)

        elif node_type == "database" and db_type == "postgres":
            conn_info           = dict(data["connection"])
            conn_info["dbname"] = data["db_name"]
            path = self.build_breadcrumb_path(item)
            self.connection_path[path] = conn_info
            if self.path_dropdown.findText(path) == -1:
                self.path_dropdown.addItem(path)
            self.path_dropdown.setCurrentText(path)
            self.load_postgres_objects_bottom(data)
        else:
            self.clear_bottom_pane()

    #THREAD SQLite bottom pane

    def load_sqlite_objects_bottom(self, db_path):
        self.bottom_left_tree.clear()
        self.bottom_left_tree.setHeaderLabels(["Name", "Type"])

        worker = DBWorker(self._fetch_sqlite_objects, db_path)
        worker.signals.finished.connect(
            lambda data: self._populate_sqlite_bottom(data, db_path))
        worker.signals.error.connect(
            lambda e: QMessageBox.warning(self, "DB Error", e))
        self._start_worker(worker)

    def _fetch_sqlite_objects(self, db_path):
        conn   = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
        tables = [r[0] for r in cursor.fetchall()]
        cursor.execute("SELECT name FROM sqlite_master WHERE type='view'  ORDER BY name;")
        views  = [r[0] for r in cursor.fetchall()]
        conn.close()
        return {"tables": tables, "views": views}

    def _populate_sqlite_bottom(self, data, db_path):
        tables_node = self.make_tree_item(
            self.bottom_left_tree, "Tables", "Folder", "folder")
        for name in data["tables"]:
            t = self.make_tree_item(tables_node, name, "Table", "table")
            t.setData(0, Qt.ItemDataRole.UserRole, {
                "type": "table", "table": name, "db_type": "sqlite", "path": db_path})

        views_node = self.make_tree_item(
            self.bottom_left_tree, "Views", "Folder", "folder")
        for name in data["views"]:
            v = self.make_tree_item(views_node, name, "View", "view")
            v.setData(0, Qt.ItemDataRole.UserRole, {
                "type": "view", "table": name, "db_type": "sqlite", "path": db_path})

    #Postgres bottom pane 

    def load_postgres_objects_bottom(self, data):
        self.bottom_left_tree.clear()
        self.bottom_left_tree.setHeaderLabels(["Name", "Type"])

        worker = DBWorker(self._fetch_postgres_objects, data)
        worker.signals.finished.connect(
            lambda result: self._populate_postgres_bottom(result, data))
        worker.signals.error.connect(
            lambda e: QMessageBox.warning(self, "PostgreSQL Error", e))
        self._start_worker(worker)

    def _fetch_postgres_objects(self, data):
        import psycopg2
        conn_info = data["connection"]
        db_name   = data["db_name"]

        conn = psycopg2.connect(
            host=conn_info["host"], port=conn_info["port"],
            user=conn_info["user"], password=conn_info["password"],
            dbname=db_name, sslmode=conn_info.get("sslmode","require"))
        cursor = conn.cursor()

        cursor.execute("""
            SELECT schema_name FROM information_schema.schemata
            WHERE schema_name NOT IN ('pg_catalog','information_schema','pg_toast')
            ORDER BY schema_name;
        """)
        schemas = [r[0] for r in cursor.fetchall()]

        schema_data = {}
        for schema in schemas:
            cursor.execute("""
                SELECT table_name FROM information_schema.tables
                WHERE table_schema = %s AND table_type = 'BASE TABLE'
                ORDER BY table_name;
            """, (schema,))
            tables = [r[0] for r in cursor.fetchall()]

            cursor.execute("""
                SELECT table_name FROM information_schema.views
                WHERE table_schema = %s ORDER BY table_name;
            """, (schema,))
            views = [r[0] for r in cursor.fetchall()]

            cursor.execute("""
                SELECT c.table_name, c.column_name, c.data_type
                FROM information_schema.columns c
                JOIN information_schema.tables t
                  ON t.table_name = c.table_name AND t.table_schema = c.table_schema
                WHERE c.table_schema = %s AND t.table_type = 'BASE TABLE'
                ORDER BY c.table_name, c.ordinal_position;
            """, (schema,))
            columns = cursor.fetchall()
            schema_data[schema] = {"tables": tables, "views": views, "columns": columns}

        fdws = []
        try:
            cursor.execute("""
                SELECT foreign_data_wrapper_name
                FROM information_schema.foreign_data_wrappers
                ORDER BY foreign_data_wrapper_name;
            """)
            fdws = [r[0] for r in cursor.fetchall()]
        except Exception:
            pass

        exts = []
        try:
            cursor.execute("SELECT extname FROM pg_extension ORDER BY extname;")
            exts = [r[0] for r in cursor.fetchall()]
        except Exception:
            pass

        conn.close()
        return {"schemas": schemas, "schema_data": schema_data, "fdws": fdws, "exts": exts}

    def _populate_postgres_bottom(self, result, data):
        conn_info   = data["connection"]
        db_name     = data["db_name"]
        schemas     = result["schemas"]
        schema_data = result["schema_data"]

        schemas_folder = self.make_tree_item(
            self.bottom_left_tree, "Schemas", "Folder", "folder")

        for schema in schemas:
            sd = schema_data[schema]
            schema_node = self.make_tree_item(schemas_folder, schema, "Schema", "folder")
            schema_node.setData(0, Qt.ItemDataRole.UserRole, {
                "type": "schema", "schema": schema,
                "db_name": db_name, "db_type": "postgres", "connection": conn_info})

            tables_folder = self.make_tree_item(schema_node, "Tables", "Folder", "folder")
            for tbl in sd["tables"]:
                t = self.make_tree_item(tables_folder, tbl, "Table", "table")
                t.setData(0, Qt.ItemDataRole.UserRole, {
                    "type": "table", "table": tbl, "schema": schema,
                    "db_name": db_name, "db_type": "postgres", "connection": conn_info})

            views_folder = self.make_tree_item(schema_node, "Views", "Folder", "folder")
            for vw in sd["views"]:
                v = self.make_tree_item(views_folder, vw, "View", "view")
                v.setData(0, Qt.ItemDataRole.UserRole, {
                    "type": "view", "table": vw, "schema": schema,
                    "db_name": db_name, "db_type": "postgres", "connection": conn_info})

            columns_folder = self.make_tree_item(schema_node, "Columns", "Folder", "column")
            for tbl, col, dtype in sd["columns"]:
                col_item = self.make_tree_item(
                    columns_folder, f"{tbl}.{col}", "Column", "column")
                col_item.setToolTip(0, f"Type: {dtype}")
                col_item.setData(0, Qt.ItemDataRole.UserRole, {
                    "type": "column", "column": col, "table": tbl,
                    "schema": schema, "db_name": db_name,
                    "db_type": "postgres", "connection": conn_info})

        fdw_folder = self.make_tree_item(
            self.bottom_left_tree, "Foreign Data Wrappers", "Folder", "folder")
        for fdw in result["fdws"]:
            self.make_tree_item(fdw_folder, fdw, "Foreign Data Wrapper", "key")

        ext_folder = self.make_tree_item(
            self.bottom_left_tree, "Extensions", "Folder", "folder")
        for ext in result["exts"]:
            self.make_tree_item(ext_folder, ext, "Extension", "key")

    #BOTTOM TREE CONTEXT MENU 

    def open_bottom_tree_menu(self, position):
        item = self.bottom_left_tree.itemAt(position)
        if not item:
            return
        data = item.data(0, Qt.ItemDataRole.UserRole)
        if not isinstance(data, dict) or data.get("type") not in ("table","view"):
            return

        menu = qtw.QMenu()
        view_data_act  = QAction("View/Edit Data", self)
        export_act     = QAction("Export Rows",    self)
        properties_act = QAction("Properties",     self)
        scripts_menu   = qtw.QMenu("Scripts", self)
        scripts_menu.addAction(QAction("CREATE Script", self))
        scripts_menu.addAction(QAction("INSERT Script", self))
        scripts_menu.addAction(QAction("DELETE Script", self))
        scripts_menu.addAction(QAction("UPDATE Script", self))
        menu.addAction(view_data_act)
        menu.addAction(export_act)
        menu.addAction(properties_act)
        menu.addMenu(scripts_menu)
        view_data_act.triggered.connect(lambda: self.view_table_data_from_bottom(data))
        menu.exec(self.bottom_left_tree.viewport().mapToGlobal(position))

    #THREAD View table 

    def view_table_data_from_bottom(self, data):
        worker = DBWorker(self._fetch_table_data, data)
        worker.signals.finished.connect(self._populate_output_table)
        worker.signals.error.connect(
            lambda e: QMessageBox.warning(self, "Error", e))
        self._start_worker(worker)

    def _fetch_table_data(self, data):
        table_name = data.get("table")
        db_type    = data.get("db_type")

        if db_type == "postgres":
            import psycopg2
            conn_info = data["connection"]
            conn = psycopg2.connect(
                host=conn_info["host"], port=conn_info["port"],
                user=conn_info["user"], password=conn_info["password"],
                dbname=data["db_name"], sslmode=conn_info.get("sslmode","require"))
            cursor = conn.cursor()
            schema = data.get("schema","public")
            cursor.execute(f'SELECT * FROM "{schema}"."{table_name}" LIMIT 100')
        else:
            conn   = sqlite3.connect(data["path"])
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 100")

        rows      = cursor.fetchall()
        col_names = [desc[0] for desc in cursor.description]
        conn.close()
        return {"rows": rows, "col_names": col_names}

    def _populate_output_table(self, result):
        rows      = result["rows"]
        col_names = result["col_names"]
        self.data_output_table.clear()
        self.data_output_table.setRowCount(len(rows))
        self.data_output_table.setColumnCount(len(col_names))
        self.data_output_table.setHorizontalHeaderLabels(col_names)
        for row_idx, row_data in enumerate(rows):
            for col_idx, value in enumerate(row_data):
                self.data_output_table.setItem(
                    row_idx, col_idx, qtw.QTableWidgetItem(str(value)))
        self.output_tabs.setCurrentIndex(0)

    def clear_bottom_pane(self):
        self.bottom_left_tree.clear()

    #THREAD: Execute query 

    def execute_query(self):
        editor = self.query_tabs.currentWidget()
        if not isinstance(editor, qtw.QTextEdit):
            return
        sql = editor.toPlainText().strip()
        if not sql:
            QMessageBox.warning(self, "Empty Query", "No SQL to execute.")
            return
        db_path = editor.property("db_path")
        if not db_path:
            QMessageBox.warning(self, "Error",
                "No database selected. Click a database in the tree first.")
            return

        self.execute_query_act.setEnabled(False)
        self.execute_tool_act.setEnabled(False)
        self.messages_box.append("Running query…")

        worker = DBWorker(self._run_query, sql, db_path)
        worker.signals.finished.connect(self._on_query_finished)
        worker.signals.error.connect(self._on_query_error)
        self._start_worker(worker)

    def _run_query(self, sql, db_path):
        if isinstance(db_path, dict):
            import psycopg2
            conn = psycopg2.connect(
                host=db_path["host"],    
                port=db_path["port"],
                user=db_path["user"],    
                password=db_path["password"],
                dbname=db_path["dbname"], 
                sslmode=db_path.get("sslmode","require"))
            cursor = conn.cursor()
            cursor.execute(sql)
            try:
                rows      = cursor.fetchall()
                col_names = [d[0] for d in cursor.description]
            except Exception:
                rows, col_names = [], []
            conn.commit()
            conn.close()
            return {"rows": rows, "col_names": col_names}
        else:
            conn   = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.executescript(sql)
            conn.commit()
            conn.close()
            return {"rows": [], "col_names": []}

    def _on_query_finished(self, result):
        self.execute_query_act.setEnabled(True)
        self.execute_tool_act.setEnabled(True)
        if result["col_names"]:
            self._populate_output_table(result)
        self.messages_box.append("Query executed successfully.")
        self.output_tabs.setCurrentIndex(1)

    def _on_query_error(self, error_msg):
        self.execute_query_act.setEnabled(True)
        self.execute_tool_act.setEnabled(True)
        self.messages_box.append(f"Error: {error_msg}")
        self.output_tabs.setCurrentIndex(1)
        QMessageBox.warning(self, "SQL Error", error_msg)

    #VIEW TABLE DATA

    def view_table_data(self, table_name):
        editor  = self.query_tabs.currentWidget()
        db_path = editor.property("db_path")
        if not db_path:
            QMessageBox.warning(self, "Error", "No database selected")
            return

        data = {"table": table_name}
        if isinstance(db_path, dict):
            data.update({
                "db_type": "postgres", "connection": db_path,
                "db_name": db_path.get("dbname",""),
                "schema": db_path.get("schema","public")
            })
        else:
            data.update({"db_type": "sqlite", "path": db_path})

        worker = DBWorker(self._fetch_table_data, data)
        worker.signals.finished.connect(self._populate_output_table)
        worker.signals.error.connect(
            lambda e: QMessageBox.warning(self, "Error", e))
        self._start_worker(worker)

    #CONTEXT MENU 

    def open_tree_menu(self, position):
        item = self.upper_tree_widget.itemAt(position)
        if not item:
            return
        data = item.data(0, Qt.ItemDataRole.UserRole)
        menu = qtw.QMenu()

        if isinstance(data, dict) and data["type"] == "server":
            act = QAction("Add Group", self)
            act.triggered.connect(lambda: self.create_group_dialog(item))
            menu.addAction(act)

        elif isinstance(data, dict) and data["type"] == "group":
            if data.get("db_type") == "postgres":
                act = QAction("New PostgreSQL Connection", self)
                act.triggered.connect(lambda checked, itm=item: self.open_postgres_connection_dialog(itm))
                menu.addAction(act)
            else:
                act = QAction("Create New Connection", self)
                act.triggered.connect(lambda checked, itm=item: self.create_connection_dialog(itm))
                menu.addAction(act)

        elif isinstance(data, dict) and data["type"] == "connection":
            view_act   = QAction("View Details",      self)
            edit_act   = QAction("Edit Connection",   self)
            delete_act = QAction("Delete Connection", self)
            erd_act    = QAction("Generate ERD",      self)
            view_act.triggered.connect(lambda:   self.view_connection_details(item))
            edit_act.triggered.connect(lambda:   self.edit_connection(item))
            delete_act.triggered.connect(lambda: self.delete_connection(item))
            erd_act.triggered.connect(lambda:    self.generate_erd(item))
            menu.addAction(view_act)
            menu.addAction(edit_act)
            menu.addSeparator()
            menu.addAction(delete_act)
            menu.addSeparator()
            menu.addAction(erd_act)

        menu.exec(self.upper_tree_widget.viewport().mapToGlobal(position))

    #VIEW CONNECTION DETAILS 

    def view_connection_details(self, item):
        data   = item.data(0, Qt.ItemDataRole.UserRole)
        dialog = qtw.QDialog(self)
        dialog.setWindowTitle("Connection Details")
        dialog.resize(420, 280)
        main_layout   = qtw.QVBoxLayout(dialog)
        main_layout.setContentsMargins(15, 15, 15, 15)
        center_widget = qtw.QWidget()
        center_layout = qtw.QFormLayout(center_widget)
        center_layout.setVerticalSpacing(12)
        center_layout.setHorizontalSpacing(20)
        bold_font = QFont(); bold_font.setBold(True)

        def add_row(lbl, val):
            l = qtw.QLabel(lbl); l.setFont(bold_font)
            v = qtw.QLabel(val if val else "—"); v.setStyleSheet("color:#333;")
            center_layout.addRow(l, v)

        if data.get("db_type") == "sqlite":
            path = data.get("path","")
            add_row("Name:", item.text(0))
            add_row("Type:", "SQLite")
            add_row("Database Path:", path)
            add_row("File Name:", os.path.basename(path) if path else "—")

        elif data.get("db_type") == "postgres":
            c = data.get("connection", {})
            add_row("Name:",       str(data.get("name")))
            add_row("Short Name:", str(data.get("short_name")))
            add_row("Database:",   str(data.get("database")))
            add_row("Type:",       "PostgreSQL")
            add_row("Host:",       str(c.get("host")))
            add_row("Port:",       str(c.get("port")))
            add_row("User:",       str(c.get("user")))

        main_layout.addStretch()
        main_layout.addWidget(center_widget, alignment=Qt.AlignmentFlag.AlignCenter)
        main_layout.addStretch()
        btn_layout = qtw.QHBoxLayout(); btn_layout.addStretch()
        ok_btn = QPushButton("OK"); ok_btn.setFixedWidth(80)
        ok_btn.setStyleSheet(
            "QPushButton{padding:6px 12px;background-color:#0000FF;color:white;border-radius:4px;}"
            "QPushButton:hover{background-color:#0096FF;}")
        ok_btn.clicked.connect(dialog.accept)
        btn_layout.addWidget(ok_btn)
        main_layout.addLayout(btn_layout)
        dialog.exec()

    #EDIT CONNECTION 

    def edit_connection(self, item):
        data = item.data(0, Qt.ItemDataRole.UserRole)
        if not data or data.get("type") != "connection":
            QMessageBox.warning(self, "Error", "Invalid connection selected")
            return
        dialog = qtw.QDialog(self)
        dialog.setWindowTitle("Edit Connection")
        dialog.resize(420, 250)
        main_layout = qtw.QVBoxLayout(dialog)
        form_layout = qtw.QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        name_input       = qtw.QLineEdit(item.text(0))
        short_name_input = qtw.QLineEdit(data.get("short_name",""))
        path_input       = qtw.QLineEdit(data.get("path",""))
        browse_btn       = QPushButton("Browse")
        path_row = qtw.QHBoxLayout()
        path_row.addWidget(path_input); path_row.addWidget(browse_btn)
        form_layout.addRow("Connection Name:", name_input)
        form_layout.addRow("Short Name:",      short_name_input)
        form_layout.addRow("Database Path:",   path_row)
        main_layout.addLayout(form_layout)
        browse_btn.clicked.connect(lambda: path_input.setText(
            QFileDialog.getOpenFileName(self,"Select Database","","SQLite DB (*.db *.sqlite)")[0]))
        btn_row = qtw.QHBoxLayout(); btn_row.addStretch()
        cancel_btn = QPushButton("Cancel"); update_btn = QPushButton("Update")
        btn_row.addWidget(cancel_btn); btn_row.addWidget(update_btn)
        main_layout.addLayout(btn_row)
        cancel_btn.clicked.connect(dialog.close)

        def do_update():
            new_name = name_input.text().strip()
            if not new_name:
                QMessageBox.warning(self, "Error", "Connection name cannot be empty"); return
            worker = DBWorker(
                self._update_connection_in_db,
                data.get("id"), new_name, path_input.text().strip())
            worker.signals.finished.connect(lambda _: (
                item.setText(0, new_name),
                data.update({"path": path_input.text().strip(),
                             "short_name": short_name_input.text().strip()}),
                item.setData(0, Qt.ItemDataRole.UserRole, data),
                QMessageBox.information(self, "Success", "Connection updated successfully"),
                dialog.accept()
            ))
            worker.signals.error.connect(lambda e: QMessageBox.critical(self, "Error", e))
            self._start_worker(worker)

        update_btn.clicked.connect(do_update)
        dialog.exec()

    def _update_connection_in_db(self, conn_id, new_name, new_path):
        c = sqlite3.connect(r"C:\PythonBootCamp\PracticeProjects\hierarchy.db")
        c.execute("UPDATE usf_connections SET name=?,db_path=? WHERE id=?",
                  (new_name, new_path, conn_id))
        c.commit(); c.close()
        return True

    def delete_connection(self, item):
        reply = QMessageBox.question(self, "Confirm Delete", "Delete this connection?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            parent = item.parent()
            if parent:
                parent.removeChild(item)

    def generate_erd(self, item):
        QMessageBox.information(self, "ERD", "Generate ERD clicked")

    def open_table_menu(self, position):
        row = self.bottom_left_widget.currentRow()
        if row < 0:
            return
        table_name = self.bottom_left_widget.item(row, 0).text()
        menu = qtw.QMenu()
        view_act = QAction("View/Edit Data", self)
        view_act.triggered.connect(lambda: self.view_table_data(table_name))
        menu.addAction(view_act)
        menu.exec(self.bottom_left_widget.viewport().mapToGlobal(position))

    #Create Table (Threaded)

    def create_table(self):
        item = self.upper_tree_widget.currentItem()
        if not item:
            QMessageBox.warning(self, "Selection Required", "Choose a database first"); return
        data = item.data(0, Qt.ItemDataRole.UserRole)
        if not isinstance(data, dict) or data.get("type") != "connection":
            QMessageBox.warning(self, "Selection Required", "Choose a database first"); return
        db_path = data["path"]
        table_name, ok = QInputDialog.getText(self, "Create Table", "Table Name:")
        if not ok or not table_name:
            return

        worker = DBWorker(self._create_table_in_db, db_path, table_name)
        worker.signals.finished.connect(lambda _: (
            QMessageBox.information(self, "Success", f"Table '{table_name}' created"),
            self.load_sqlite_objects_bottom(db_path)
        ))
        worker.signals.error.connect(lambda e: QMessageBox.warning(self, "SQL Error", e))
        self._start_worker(worker)

    def _create_table_in_db(self, db_path, table_name):
        conn   = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(f"CREATE TABLE {table_name} (id INTEGER PRIMARY KEY)")
        conn.commit(); conn.close()
        return True

    def create_view(self):
        item = self.upper_tree_widget.currentItem()
        if not item:
            return
        data = item.data(0, Qt.ItemDataRole.UserRole)
        if not isinstance(data, dict) or data.get("type") != "connection":
            QMessageBox.warning(self, "Error", "Select a database first"); return
        db_path   = data["path"]
        view_name, ok = QInputDialog.getText(self, "Create View", "View Name:")
        if not ok or not view_name:
            return
        query = self.query_tabs.currentWidget().toPlainText()

        worker = DBWorker(self._create_view_in_db, db_path, view_name, query)
        worker.signals.finished.connect(
            lambda _: QMessageBox.information(self, "Success", "View created"))
        worker.signals.error.connect(lambda e: QMessageBox.warning(self, "Error", e))
        self._start_worker(worker)

    def _create_view_in_db(self, db_path, view_name, query):
        conn   = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(f"CREATE VIEW {view_name} AS {query}")
        conn.commit(); conn.close()
        return True

    #CONNECTION DIALOGS 

    def create_group_dialog(self, root_item):
        dialog = qtw.QDialog(self); dialog.setWindowTitle("New Group"); dialog.resize(500, 250)
        layout = QVBoxLayout(dialog)
        l1 = qtw.QLabel("Create Connection Group")
        l1.setStyleSheet("QLabel{color:Black;font-weight:Bold;font-size:20px}")
        l2 = qtw.QLabel("Enter a group name for organizing connections")
        l2.setStyleSheet("color:gray;font-size:11px;")
        group_input = qtw.QLineEdit(); group_input.setPlaceholderText("Group Name")
        group_input.setStyleSheet(
            "QLineEdit{padding:10px;margin-bottom:20px;border:1px solid lightgray;border-radius:6px;}")
        layout.addWidget(l1); layout.addWidget(l2); layout.addWidget(group_input)
        layout.setSpacing(20)
        buttons = QHBoxLayout(); buttons.setSpacing(10)
        cancel_btn = QPushButton("Cancel"); create_btn = QPushButton("Create")
        cancel_btn.setFixedWidth(60); create_btn.setFixedWidth(60)
        create_btn.setStyleSheet(
            "QPushButton{background-color:#0078D7;" \
            "color:white;border-radius:6px;padding:6px;}"
            "QPushButton:hover{background-color:#005EA6;}")
        cancel_btn.setStyleSheet(
            "QPushButton{background-color:lightgray;" \
            "color:black;border-radius:6px;padding:6px;}"
            "QPushButton:hover{background-color:gray;}")
        buttons.addStretch(); buttons.addWidget(cancel_btn); buttons.addWidget(create_btn)
        layout.addLayout(buttons)
        cancel_btn.clicked.connect(dialog.reject)
        create_btn.clicked.connect(lambda: self.insert_group(dialog, root_item, group_input))
        dialog.exec()

    def insert_group(self, dialog, root_item, group_input):
        group_name = group_input.text().strip()
        if not group_name:
            QMessageBox.warning(self, "Missing Info", "Group name required"); return
        root_data = root_item.data(0, Qt.ItemDataRole.UserRole)
        type_id   = root_data["id"]

        worker = DBWorker(self._insert_group_in_db, group_name, type_id)
        worker.signals.finished.connect(lambda _: (dialog.accept(), self.load_tree()))
        worker.signals.error.connect(lambda e: QMessageBox.warning(self, "Error", e))
        self._start_worker(worker)

    def _insert_group_in_db(self, group_name, type_id):
        conn = sqlite3.connect(r"C:\PythonBootCamp\PracticeProjects\hierarchy.db")
        conn.execute(
            "INSERT INTO usf_connection_groups (name,connection_type_id) VALUES (?,?)",
            (group_name, type_id))
        conn.commit(); conn.close()
        return True

    def create_connection_dialog(self, group_item, db_type="sqlite"):
        dialog = qtw.QDialog(self)
        dialog.setWindowTitle(f"New {db_type.capitalize()} Connection")
        dialog.resize(520, 380)
        layout = qtw.QVBoxLayout(dialog)
        title    = qtw.QLabel("SQLite Connection" if db_type=="sqlite" else "PostgreSQL Connection")
        subtitle = qtw.QLabel(
            "Select or create a database file" if db_type=="sqlite"
            else "Enter PostgreSQL connection details")
        title.setStyleSheet("QLabel{color:black;font-weight:bold;font-size:20px;}")
        subtitle.setStyleSheet("QLabel{color:gray;font-size:11px;}")
        layout.addWidget(title); layout.addWidget(subtitle)
        conn_name = qtw.QLineEdit(); conn_name.setPlaceholderText("Connection Name")
        layout.addWidget(conn_name)

        if db_type == "sqlite":
            short_name    = qtw.QLineEdit(); short_name.setPlaceholderText("Short Name")
            db_path_field = qtw.QLineEdit(); db_path_field.setPlaceholderText("Database Path")
            layout.addWidget(short_name); layout.addWidget(db_path_field)
            path_row      = qtw.QHBoxLayout()
            browse_btn    = qtw.QPushButton("Browse")
            create_db_btn = qtw.QPushButton("Create New DB")
            path_row.addWidget(browse_btn); path_row.addWidget(create_db_btn)
            layout.addLayout(path_row)
            browse_btn.clicked.connect(lambda: self.browse_database(db_path_field))
            create_db_btn.clicked.connect(lambda: self.create_new_database(db_path_field))
        else:
            host_input     = qtw.QLineEdit(); host_input.setPlaceholderText("Host")
            port_input     = qtw.QLineEdit(); port_input.setText("5432")
            user_input     = qtw.QLineEdit(); user_input.setPlaceholderText("Username")
            password_input = qtw.QLineEdit()
            password_input.setEchoMode(qtw.QLineEdit.EchoMode.Password)
            password_input.setPlaceholderText("Password")
            dbname_input   = qtw.QLineEdit()
            dbname_input.setPlaceholderText("Database Name (e.g. test_database)")
            for w in [host_input, port_input, user_input, password_input, dbname_input]:
                layout.addWidget(w)

        button_layout = qtw.QHBoxLayout()
        cancel_btn = qtw.QPushButton("Cancel"); save_btn = qtw.QPushButton("Save")
        save_btn.setStyleSheet(
            "QPushButton{background-color:#0078D7;" 
            "color:white;" 
            "border-radius:6px;" \
            "padding:6px;}"
            "QPushButton:hover{background-color:#005EA6;}")
        cancel_btn.setStyleSheet(
            "QPushButton{background-color:lightgray;" \
            "color:black;" \
            "border-radius:6px;" \
            "padding:6px;}"
            "QPushButton:hover{background-color:#005EA6;" \
            "color:white;}")
        button_layout.addStretch()
        button_layout.addWidget(cancel_btn); button_layout.addWidget(save_btn)
        layout.addLayout(button_layout)
        cancel_btn.clicked.connect(dialog.reject)

        if db_type == "sqlite":
            save_btn.clicked.connect(lambda: self.save_connection(
                group_item, conn_name.text(), short_name.text(),
                db_path_field.text(), "sqlite", dialog))
        else:
            save_btn.clicked.connect(lambda: self.save_postgres_connection(
                group_item, conn_name, host_input, port_input,
                user_input, password_input, dbname_input, dialog))
        dialog.exec()

    def open_postgres_connection_dialog(self, item, _=None):
        self.create_connection_dialog(item, db_type="postgres")

    def save_postgres_connection(self, group_item, conn_name, host_input, port_input, user_input, password_input, dbname_input, dialog):
        import json
        name     = conn_name.text().strip()
        host     = host_input.text().strip()
        port     = port_input.text().strip()
        user     = user_input.text().strip()
        password = password_input.text().strip()
        dbname   = dbname_input.text().strip() if dbname_input else "postgres"
        if not all([name, host, port, user, password]):
            QMessageBox.warning(self, "Missing Info", "All fields are required"); return
        db_path_val = json.dumps({
            "host": host, 
            "port": int(port), 
            "user": user,
            "password": password, 
            "dbname": dbname, 
            "sslmode": "require"})
        group_data = group_item.data(0, Qt.ItemDataRole.UserRole)

        worker = DBWorker(self._save_connection_in_db,
                          name, None, db_path_val, "postgres", group_data["id"])
        worker.signals.finished.connect(lambda _: (dialog.accept(), self.load_tree()))
        worker.signals.error.connect(lambda e: QMessageBox.warning(self, "Error", e))
        self._start_worker(worker)

    def save_connection(self, group_item, conn_name, short_name=None, db_path=None,
                        db_type="sqlite", dialog=None):
        name  = conn_name.strip() if isinstance(conn_name, str) else conn_name.text().strip()
        path  = db_path.strip()   if isinstance(db_path,   str) else (db_path.text().strip() if db_path else "")
        short = short_name.strip() if isinstance(short_name, str) else (short_name.text().strip() if short_name else name)
        if not name or not path:
            QMessageBox.warning(self, "Missing Info",
                                "Connection Name and Database Path required"); return
        group_data = group_item.data(0, Qt.ItemDataRole.UserRole)

        worker = DBWorker(self._save_connection_in_db,
                          name, short, path, "sqlite", group_data["id"])
        worker.signals.finished.connect(lambda _: (
            dialog.accept() if dialog else None, self.load_tree()))
        worker.signals.error.connect(lambda e: QMessageBox.warning(self, "Error", e))
        self._start_worker(worker)

    def _save_connection_in_db(self, name, short_name, db_path, db_type, group_id):
        conn = sqlite3.connect(r"C:\PythonBootCamp\PracticeProjects\hierarchy.db")
        conn.execute(
            "INSERT INTO usf_connections "
            "(name,short_name,db_path,connection_type,usage_count,connection_group_id) "
            "VALUES (?,?,?,?,?,?)",
            (name, short_name, db_path, db_type, 0, group_id))
        conn.commit(); conn.close()
        return True

    def browse_database(self, db_path_field):
        f, _ = QFileDialog.getOpenFileName(
            self, "Select SQLite Database", "", "SQLite Database (*.db *.sqlite)")
        if f:
            db_path_field.setText(f)

    def create_new_database(self, db_path_field):
        f, _ = QFileDialog.getSaveFileName(
            self, "Create SQLite Database", "", "SQLite Database (*.db)")
        if f:
            if not f.endswith(".db"):
                f += ".db"
            conn = sqlite3.connect(f); conn.close()
            db_path_field.setText(f)

    #Breadcrumb 

    def build_breadcrumb_path(self, item):
        parts = []
        while item:
            parts.insert(0, item.text(0))
            item = item.parent()
        return " -> ".join(parts)

    def on_path_selected(self, path):
        if path in self.connection_path:
            self.active_db_path = self.connection_path[path]
            editor = self.query_tabs.currentWidget()
            if editor:
                editor.setProperty("db_path", self.active_db_path)

    #Tabs 

    def save_open_tabs(self):
        open_files = []
        for i in range(self.query_tabs.count()):
            editor = self.query_tabs.widget(i)
            fp = editor.property("file_path")
            if fp:
                open_files.append(fp)
        self.settings.setValue("open_tabs", open_files)

    def closeEvent(self, event):
        self.save_open_tabs()
        super().closeEvent(event)

    def close_tab(self, index):
        if self.query_tabs.count() > 1:
            editor = self.query_tabs.widget(index)
            self.query_tabs.removeTab(index)
            editor.deleteLater()
            self.renumber_tabs()
            self.save_open_tabs()

    def restore_tabs(self):
        open_files = self.settings.value("open_tabs", [])
        if not open_files:
            return
        for path in open_files:
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
                editor = qtw.QTextEdit()
                editor.setText(content)
                SQLHighlighter(editor.document())
                editor.setProperty("file_path", path)
                self.query_tabs.addTab(editor, os.path.basename(path))

    def create_new_worksheet(self):
        new_editor = qtw.QTextEdit()
        new_editor.setPlaceholderText("Write your query")
        new_editor.setProperty("db_path", self.active_db_path)
        SQLHighlighter(new_editor.document())
        self.query_tabs.addTab(new_editor, f"Worksheet{self.query_tabs.count()+1}")
        self.query_tabs.setCurrentWidget(new_editor)

    def renumber_tabs(self):
        for i in range(self.query_tabs.count()):
            self.query_tabs.setTabText(i, f"Worksheet{i+1}")

    #FILE 

    def openFile(self):
        f, _ = QFileDialog.getOpenFileName(self, "Open SQL File", "", "SQL Files(*.sql)")
        if not f:
            return
        if not f.lower().endswith(".sql"):
            QMessageBox.warning(self, "Invalid File", "Only .sql files are supported."); return
        try:
            with open(f, "r") as fh:
                content = fh.read()
            editor = self.query_tabs.currentWidget()
            if isinstance(editor, qtw.QTextEdit):
                editor.setText(content)
                editor.setProperty("file_path", f)
                self.query_tabs.setTabText(
                    self.query_tabs.currentIndex(),
                    os.path.splitext(os.path.basename(f))[0])
        except Exception as e:
            QMessageBox.warning(self, "File Error", f"Cannot open file:\n{str(e)}")

    def saveToFile(self):
        editor = self.query_tabs.currentWidget()
        if not isinstance(editor, qtw.QTextEdit):
            return
        content   = editor.toPlainText()
        file_path = editor.property("file_path")
        if file_path and file_path.lower().endswith(".sql"):
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(content)
                self.statusBar().showMessage(f"Saved: {os.path.basename(file_path)}", 3000)
            except Exception as e:
                QMessageBox.warning(self, "Save Error", str(e))
        else:
            f, _ = QFileDialog.getSaveFileName(self, "Save SQL file", "", "SQL Files (*.sql)")
            if not f:
                return
            if not f.lower().endswith(".sql"):
                f += ".sql"
            try:
                with open(f, "w", encoding="utf-8") as fh:
                    fh.write(content)
                editor.setProperty("file_path", f)
                self.query_tabs.setTabText(
                    self.query_tabs.currentIndex(),
                    os.path.splitext(os.path.basename(f))[0])
                self.statusBar().showMessage(f"Saved as: {os.path.basename(f)}", 4000)
            except Exception as e:
                QMessageBox.warning(self, "Save Error", str(e))


if __name__ == '__main__':
    app = qtw.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())