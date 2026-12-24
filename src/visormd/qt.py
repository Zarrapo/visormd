"""Acceso a Qt: PySide6 o, si no está, PyQt6.

Hay distribuciones donde el PySide6 disponible no es compatible con su Qt.
La variable VISORMD_QT=pyqt6 fuerza PyQt6, para probarlo.
"""
# ruff: noqa: F401

import os

try:
    if os.environ.get("VISORMD_QT") == "pyqt6":
        raise ImportError
    from PySide6.QtCore import QByteArray, QEvent, QIODevice, QMimeDatabase, QSaveFile, QSettings, QSize, Qt, QTimer, QUrl
    from PySide6.QtGui import QAction, QColor, QDesktopServices, QFont, QFontMetricsF, QGuiApplication, QIcon, QKeyEvent, QKeySequence, QPainter, QPixmap, QSyntaxHighlighter, QTextCharFormat, QTextCursor, QTextOption
    from PySide6.QtSvg import QSvgRenderer
    from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineSettings
    from PySide6.QtWebEngineWidgets import QWebEngineView
    from PySide6.QtWidgets import QApplication, QDialog, QFileDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMenu, QMessageBox, QPlainTextEdit, QPushButton, QSizePolicy, QSplitter, QStackedWidget, QStyledItemDelegate, QStyleOptionViewItem, QTextEdit, QToolBar, QToolButton, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget
except ImportError:
    from PyQt6.QtCore import QByteArray, QEvent, QIODevice, QMimeDatabase, QSaveFile, QSettings, QSize, Qt, QTimer, QUrl
    from PyQt6.QtGui import QAction, QColor, QDesktopServices, QFont, QFontMetricsF, QGuiApplication, QIcon, QKeyEvent, QKeySequence, QPainter, QPixmap, QSyntaxHighlighter, QTextCharFormat, QTextCursor, QTextOption
    from PyQt6.QtSvg import QSvgRenderer
    from PyQt6.QtWebEngineCore import QWebEnginePage, QWebEngineSettings
    from PyQt6.QtWebEngineWidgets import QWebEngineView
    from PyQt6.QtWidgets import QApplication, QDialog, QFileDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMenu, QMessageBox, QPlainTextEdit, QPushButton, QSizePolicy, QSplitter, QStackedWidget, QStyledItemDelegate, QStyleOptionViewItem, QTextEdit, QToolBar, QToolButton, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget
