'''
Main Python file for the protein viewer application.
'''
# External dependencies
from PySide6.QtWidgets import QApplication
import sys

# Internal dependencies
from gui.main_window import MainWindow

if __name__ == '__main__':
    app = QApplication([]) 

    window = MainWindow()
    window.show()

    sys.exit(app.exec())