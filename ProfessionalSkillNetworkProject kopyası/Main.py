import sys
from PyQt6 import QtWidgets
from EnterancePage import EnterancePage

def main():
    app = QtWidgets.QApplication(sys.argv)

    window = EnterancePage()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()