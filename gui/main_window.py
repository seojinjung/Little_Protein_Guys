'''
Main window GUI class. Sets up window from `main_window.ui` and embeds the pygfx canvas.
'''
# External dependencies
from PySide6.QtWidgets import QMainWindow, QVBoxLayout, QFileDialog, QMessageBox
from PySide6.QtUiTools import loadUiType
from rendercanvas.qt import RenderCanvas

import sys
import os

# Internal dependencies
from viewer.viewer import Viewer

# Resource path helper (for packaging with PyInstaller)
def resource_path(relative_path):
    ''' Get absolute path to resource for PyInstaller. '''
    try:
        base_path = sys._MEIPASS    # PyInstaller temp folder
    except AttributeError:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

Ui_MainWindow, _ = loadUiType(resource_path("gui/main_window.ui"))

class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()

        self.setupUi(self)
        self.setWindowTitle("Little Protein Guys")

        self.canvas = RenderCanvas()
        self.viewer = Viewer(self.canvas)

        # Manually set QV layout because for some reason I can't get it to work in Designer
        layout = layout = QVBoxLayout(self.render_container)
        layout.addWidget(self.canvas)

        # CONNECT MENU ACTIONS
        self.actionImport_file.triggered.connect(self.open_file_dialog)
        self.actionQuit.triggered.connect(self.close)
        self.actionAbout.triggered.connect(self.open_about_dialog)
        self.actionHow_to_use.triggered.connect(self.open_how_to_use_dialog)

        self.actionBackbone.triggered.connect(lambda: self.viewer.set_renderer('backbone'))
        self.actionBall_and_stick.triggered.connect(lambda: self.viewer.set_renderer('ball_and_stick'))
        self.actionLine.triggered.connect(lambda: self.viewer.set_renderer('line'))
        self.actionRibbon.triggered.connect(lambda: self.viewer.set_renderer('ribbon'))
        self.actionSpacefill.triggered.connect(lambda: self.viewer.set_renderer('spacefill'))

    def open_file_dialog(self):
        '''Open file dialog to import structure file.'''
        file_path, _ = QFileDialog.getOpenFileName(self, "Import Structure File", "", "PDB Files (*.pdb);;CIF Files (*.cif *.mmcif)")
        
        if file_path:
            self.viewer.load_protein(file_path)
        
        self.setWindowTitle(f"Little Protein Guys - {file_path.split('/')[-1]}")

    def open_about_dialog(self):
        '''Open about dialog.'''
        QMessageBox.about(
            self,
            "Thank you for trying out Little Protein Guys!",
            "Little Protein Guys (v1.0) is a (very) simplified protein visualization program written in Python, mainly utilizing BioPython, pygfx, and PySide6. It was made as a personal project to teach myself a little bit about how programs like PyMOL and Mol* might work.\n"
            "There's not much to it, but I hope you have fun playing around with it. :)\n"
            "Author: Seojin Jung (github.com/seojinjung)"
        )

    def open_how_to_use_dialog(self):
        '''Open how-to-use dialog.'''
        QMessageBox.about(
            self,
            "How to use Little Protein Guys",
            "<b>Import a structure file</b>: File > Import file. Accepts PDB or CIF files. The RCSB website (https://www.rcsb.org/) has many proteins available to download. <br>"
            "<b>Mouse controls</b>: <br> - Left click -> Rotate <br> - Scroll wheel -> Zoom <br> - Right click -> Pan<br>"
            "<b>Change protein representation</b>: View > Change viewing mode > ... <br>"
            "Only one protein and representation can be viewed at a time. Importing a different protein will replace the previous one."
        )