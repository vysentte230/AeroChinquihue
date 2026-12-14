import sys
from pathlib import Path
from PySide6.QtCore import QFile, QIODevice
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QLineEdit,
    QMessageBox,
    QPushButton,
)

CONTRASENA_GERENTE = "1234"  # Cámbiala por la contraseña real
BASE_DIR = Path(__file__).resolve().parent


def cargar_ui(nombre_archivo: str):
    ruta_ui = BASE_DIR / nombre_archivo
    archivo = QFile(str(ruta_ui))
    if not archivo.open(QIODevice.OpenModeFlag.ReadOnly):
        raise RuntimeError(f"No se pudo abrir el archivo UI: {ruta_ui}")
    try:
        loader = QUiLoader()
        widget = loader.load(archivo)
    finally:
        archivo.close()

    if widget is None:
        raise RuntimeError(f"No se pudo cargar la interfaz desde: {ruta_ui}")
    return widget


class VentanaInicio:
    def __init__(self):
        self.ui = cargar_ui("inicio.ui")
        self.ventana_gerente = None
        self.ventana_reservas = None

        self.btn_gerente = self.ui.findChild(QPushButton, "btn_gerente")
        self.btn_reservas = self.ui.findChild(QPushButton, "btn_reservas")

        if self.btn_gerente is None or self.btn_reservas is None:
            raise AttributeError(
                "Verifica que 'btn_gerente' y 'btn_reservas' existan en inicio.ui"
            )

        self.btn_gerente.clicked.connect(self.solicitar_acceso_gerente)
        self.btn_reservas.clicked.connect(self.abrir_reservas)

    def mostrar(self):
        self.ui.show()

    def _mostrar_o_activar(self, ventana):
        ventana.show()
        ventana.raise_()
        ventana.activateWindow()

    def solicitar_acceso_gerente(self):
        dialogo = cargar_ui("login_gerente.ui")
        if not isinstance(dialogo, QDialog):
            raise TypeError("login_gerente.ui debe tener como raíz un QDialog.")

        line_clave = dialogo.findChild(QLineEdit, "lineEdit_clave")
        btn_entrar = dialogo.findChild(QPushButton, "btn_entrar")

        if line_clave is None or btn_entrar is None:
            raise AttributeError(
                "Verifica que 'lineEdit_clave' y 'btn_entrar' existan en login_gerente.ui"
            )

        line_clave.setEchoMode(QLineEdit.EchoMode.Password)
        line_clave.setFocus()

        def validar():
            if line_clave.text() == CONTRASENA_GERENTE:
                dialogo.accept()
            else:
                QMessageBox.warning(
                    dialogo, "Acceso denegado", "Contraseña incorrecta."
                )
                line_clave.clear()
                line_clave.setFocus()

        btn_entrar.clicked.connect(validar)
        line_clave.returnPressed.connect(validar)

        if dialogo.exec() == QDialog.DialogCode.Accepted:
            if self.ventana_gerente is None or not self.ventana_gerente.isVisible():
                self.ventana_gerente = cargar_ui("gerente.ui")
            self._mostrar_o_activar(self.ventana_gerente)

    def abrir_reservas(self):
        # Si tu ventana de reservas ya está en otro módulo, reemplaza cargar_ui("reservas.ui")
        # por la instancia de tu clase ya lista.
        if self.ventana_reservas is None or not self.ventana_reservas.isVisible():
            self.ventana_reservas = cargar_ui("reservas.ui")
        self._mostrar_o_activar(self.ventana_reservas)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    inicio = VentanaInicio()
    inicio.mostrar()
    sys.exit(app.exec())