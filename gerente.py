import json
import sys
from datetime import date
from pathlib import Path
from PySide6.QtCore import QFile, QIODevice
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QApplication, QLabel


class GestorOperaciones:
    MARGEN_GANANCIA = 0.25

    def __init__(self, ui_path: str):
        self.ui_path = Path(ui_path)
        archivo = QFile(str(self.ui_path))
        if not archivo.open(QIODevice.ReadOnly):
            raise FileNotFoundError(f"No se pudo abrir el archivo UI: {ui_path}")

        loader = QUiLoader()
        self.ventana = loader.load(archivo)
        archivo.close()

        if self.ventana is None:
            raise RuntimeError("Error al cargar la interfaz desde el archivo .ui")

        self.actualizar_resumen()

    def _cargar_datos_del_dia(self):
        fecha_hoy = date.today().strftime("%Y-%m-%d")
        ruta_json = self.ui_path.resolve().parent / "registros.json"
        if not ruta_json.exists():
            ruta_json = self.ui_path.resolve().parent.parent / "registros.json"

        data = {}
        if ruta_json.exists():
            try:
                with open(ruta_json, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except (OSError, json.JSONDecodeError):
                data = {}

        reg = data.get("registros", {})
        pasajes_hoy = [p for p in reg.get("pasajes", []) if p.get("fecha") == fecha_hoy]
        encom_hoy = [e for e in reg.get("encomiendas", []) if e.get("fecha") == fecha_hoy]

        cant_pasajes = sum(int(p.get("cantidad", 1)) for p in pasajes_hoy)
        total_pasajes = sum(float(p.get("total", 0)) for p in pasajes_hoy)

        cant_encom = len(encom_hoy)
        total_encom = sum(float(e.get("total", 0)) for e in encom_hoy)

        return cant_pasajes, total_pasajes, cant_encom, total_encom

    def _set_texto(self, nombre_widget: str, texto: str) -> None:
        widget = self.ventana.findChild(QLabel, nombre_widget)
        if widget is not None:
            widget.setText(texto)

    def actualizar_resumen(self) -> None:
        cant_pasajes, total_pasajes, cant_encom, total_encom = self._cargar_datos_del_dia()
        suma_total = total_pasajes + total_encom
        ganancia_dia = suma_total * self.MARGEN_GANANCIA

        # Pestaña 1: Vuelos (pasajes del día)
        self._set_texto("label_4", f"Pasajes vendidos hoy: {cant_pasajes}")
        self._set_texto("label", f"Total pasajes hoy: ${total_pasajes:,.0f}".replace(",", "."))

        # Pestaña 2: Encomiendas del día
        self._set_texto("label_5", f"Encomiendas registradas hoy: {cant_encom}")
        self._set_texto("label_2", f"Total encomiendas hoy: ${total_encom:,.0f}".replace(",", "."))

        # Pestaña 3: Ganancias del día
        self._set_texto("Ganancias", f"Suma pasajes + encomiendas: ${suma_total:,.0f}".replace(",", "."))
        self._set_texto("label_3", f"Ganancia del día (25%): ${ganancia_dia:,.0f}".replace(",", "."))

    def mostrar(self) -> None:
        self.actualizar_resumen()
        self.ventana.show()
        self.ventana.raise_()
        self.ventana.activateWindow()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    ruta_ui = Path(__file__).with_name("gerente.ui")
    gestor = GestorOperaciones(str(ruta_ui))
    gestor.mostrar()
    sys.exit(app.exec())