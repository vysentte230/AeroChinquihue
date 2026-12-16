import sys
from pathlib import Path
from PySide6.QtCore import QFile, QIODevice
from PySide6.QtUiTools import QUiLoader
from gerente import GestorOperaciones
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QLineEdit,
    QMessageBox,
    QPushButton,
)

CONTRASENA_GERENTE = "676767"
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
    def __init__(self, ventana_reservas=None):
        self.ui = cargar_ui("inicio.ui")
        self.ventana_gerente = None  # Inicializar la referencia a la ventana del gerente como None
        self.ventana_reservas = ventana_reservas

        # Soporta los objectName actuales de inicio.ui y los nombres esperados
        self.btn_gerente = self.ui.findChild(QPushButton, "btn_gerente") or self.ui.findChild(QPushButton, "btn_entrar")
        self.btn_reservas = self.ui.findChild(QPushButton, "btn_reservas") or self.ui.findChild(QPushButton, "pushButton_2")

        if self.btn_gerente is None or self.btn_reservas is None:
            raise AttributeError(
                "Verifica los nombres de los botones en inicio.ui"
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
        line_clave = self.ui.findChild(QLineEdit, "lineEdit_clave")
        if line_clave is None:
            raise AttributeError("Verifica que 'lineEdit_clave' exista en inicio.ui")

        line_clave.setEchoMode(QLineEdit.EchoMode.Password)

        if line_clave.text() == CONTRASENA_GERENTE:
            line_clave.clear()
            if self.ventana_gerente is None:
                self.ventana_gerente = GestorOperaciones(str(BASE_DIR / "gerente.ui"))

            if hasattr(self.ventana_gerente, "mostrar"):
                self.ventana_gerente.mostrar()
            else:
                self._mostrar_o_activar(self.ventana_gerente)
        else:
            QMessageBox.warning(
                self.ui, "Acceso denegado", "Contraseña incorrecta."
            )
            line_clave.clear()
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
            if self.ventana_gerente is None:
                self.ventana_gerente = GestorOperaciones(str(BASE_DIR / "gerente.ui"))

            if hasattr(self.ventana_gerente, "mostrar"):
                self.ventana_gerente.mostrar()
            else:
                self._mostrar_o_activar(self.ventana_gerente)

    def abrir_reservas(self):
        if self.ventana_reservas is not None:
            self._mostrar_o_activar(self.ventana_reservas)

    def asignar_ventana_gerente(self, ventana_gerente):
        self.ventana_gerente = ventana_gerente

    def show(self):
        self.ui.show()