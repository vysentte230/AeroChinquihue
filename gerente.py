import sys
from pathlib import Path
from PySide6.QtCore import QFile, QIODevice
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QApplication, QMessageBox


class GestorOperaciones:
    MARGEN_GANANCIA = 0.25

    def __init__(self, ui_path: str):
        archivo = QFile(ui_path)
        if not archivo.open(QIODevice.ReadOnly):
            raise FileNotFoundError(f"No se pudo abrir el archivo UI: {ui_path}")

        loader = QUiLoader()
        self.ventana = loader.load(archivo)
        archivo.close()

        if self.ventana is None:
            raise RuntimeError("Error al cargar la interfaz desde el archivo .ui")

        # Datos de ejemplo registrados en el día (montos de cada vuelo y encomienda)
        self.vuelos_del_dia: list[float] = [120.0, 250.0, 180.0]
        self.encomiendas_registradas: list[float] = [45.0, 80.0, 60.0, 35.0]

        self._conectar_controles_si_existen()
        self.actualizar_resumen()

    def _conectar_controles_si_existen(self) -> None:
        # Si agregaste botones y cajas numéricas en Designer, se conectan automáticamente
        btn_vuelo = self.ventana.findChild(object, "btn_agregar_vuelo")
        inp_vuelo = self.ventana.findChild(object, "spin_monto_vuelo")
        if btn_vuelo is not None and inp_vuelo is not None:
            btn_vuelo.clicked.connect(
                lambda: self.agregar_vuelo(float(inp_vuelo.value()))
            )

        btn_encom = self.ventana.findChild(object, "btn_agregar_encomienda")
        inp_encom = self.ventana.findChild(object, "spin_monto_encomienda")
        if btn_encom is not None and inp_encom is not None:
            btn_encom.clicked.connect(
                lambda: self.agregar_encomienda(float(inp_encom.value()))
            )

    def agregar_vuelo(self, monto: float) -> None:
        if monto <= 0:
            QMessageBox.warning(self.ventana, "Monto inválido", "Ingresa un monto mayor a 0.")
            return
        self.vuelos_del_dia.append(monto)
        self.actualizar_resumen()

    def agregar_encomienda(self, monto: float) -> None:
        if monto <= 0:
            QMessageBox.warning(self.ventana, "Monto inválido", "Ingresa un monto mayor a 0.")
            return
        self.encomiendas_registradas.append(monto)
        self.actualizar_resumen()

    def _set_texto(self, nombre_widget: str, texto: str) -> None:
        widget = self.ventana.findChild(object, nombre_widget)
        if widget is not None and hasattr(widget, "setText"):
            widget.setText(texto)

    def actualizar_resumen(self) -> None:
        cant_vuelos = len(self.vuelos_del_dia)
        total_vuelos = sum(self.vuelos_del_dia)

        cant_encom = len(self.encomiendas_registradas)
        total_encom = sum(self.encomiendas_registradas)

        suma_total = total_vuelos + total_encom
        ganancia_25 = suma_total * self.MARGEN_GANANCIA

        # Ventana / Pestaña 1: Vuelos del día
        self._set_texto("lbl_total_vuelos_cant", str(cant_vuelos))
        self._set_texto("lbl_monto_vuelos", f"${total_vuelos:,.2f}")

        # Ventana / Pestaña 2: Encomiendas registradas
        self._set_texto("lbl_total_encom_cant", str(cant_encom))
        self._set_texto("lbl_monto_encom", f"${total_encom:,.2f}")

        # Ventana / Pestaña 3: Totales combinados y ganancia del 25%
        self._set_texto("lbl_res_vuelos", f"${total_vuelos:,.2f}")
        self._set_texto("lbl_res_encom", f"${total_encom:,.2f}")
        self._set_texto("lbl_suma_total", f"${suma_total:,.2f}")
        self._set_texto("lbl_ganancia_25", f"${ganancia_25:,.2f}")

    def mostrar(self) -> None:
        self.ventana.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    ruta_ui = Path(__file__).with_name("panel_vuelos_encomiendas.ui")
    gestor = GestorOperaciones(str(ruta_ui))
    gestor.mostrar()
    sys.exit(app.exec())