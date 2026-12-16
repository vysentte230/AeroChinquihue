import json
from PySide6.QtCore import QDate, Qt
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import (
    QComboBox, QDateEdit, QDoubleSpinBox, QFormLayout, QGroupBox, QHBoxLayout,
    QInputDialog, QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton,
    QAbstractSpinBox, QRadioButton, QSpinBox, QTabWidget, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QWidget,
)
from controlador import ControladorAeroChinquihue
from menu import DESTINOS, ORIGEN, clp, menu

ARCHIVO = "registros.json"
NOMBRES_CON_DESCUENTO = {
    "jeremias tapia", "brayan martinez", "vicente vargas",
    "matias riquelme", "jose menares", "joel torres",
}

ESTILO_BLANCO = """
QMainWindow, QWidget {
    background-color: #ffffff;
    color: #000000;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 13px;
}
QTabWidget::pane {
    border: 1px solid #d0d0d0;
    border-radius: 8px;
    background-color: #ffffff;
}
QTabBar::tab {
    background-color: #f2f2f2;
    color: #000000;
    border: 1px solid #d0d0d0;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    padding: 8px 18px;
    margin-right: 4px;
    font-weight: 600;
}
QTabBar::tab:selected {
    background-color: #15558f;
    color: #ffffff;
    border-color: #15558f;
}
QGroupBox {
    background-color: #ffffff;
    border: 1px solid #d5d5d5;
    border-radius: 8px;
    margin-top: 12px;
    padding: 14px 12px 10px 12px;
    font-weight: 600;
    color: #000000;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 10px;
    padding: 0 6px;
    background-color: #ffffff;
    color: #000000;
}
QLineEdit, QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox {
    background-color: #ffffff;
    color: #000000;
    border: 1px solid #bdbdbd;
    border-radius: 6px;
    padding: 6px 8px;
}
QComboBox:focus, QDateEdit:focus {
    border: 2px solid #15558f;
}
QComboBox QAbstractItemView {
    background-color: #ffffff;
    color: #000000;
    selection-background-color: #15558f;
    selection-color: #ffffff;
    border: 1px solid #000000;
}
QComboBox#combo_dest::drop-down {
    width: 0px;
    border: none;
}
QComboBox#combo_dest::down-arrow {
    image: none;
    width: 0px;
}
QPushButton {
    background-color: #f2f2f2;
    color: #000000;
    border: 1px solid #bdbdbd;
    border-radius: 6px;
    padding: 8px 14px;
    font-weight: 600;
}
QPushButton:hover {
    background-color: #e4e4e4;
}
QPushButton#btn_paso_azul {
    background-color: #ffffff;
    color: #15558f;
    border: 1.5px solid #15558f;
    border-radius: 6px;
    padding: 4px 10px;
    min-width: 34px;
    font-weight: 700;
}
QPushButton#btn_paso_azul:hover {
    background-color: #15558f;
    color: #ffffff;
}
QPushButton#btn_confirmar {
    background-color: #16a34a;
    color: #ffffff;
    border: none;
    font-size: 14px;
    font-weight: 700;
    padding: 10px 16px;
}
QPushButton#btn_confirmar:hover {
    background-color: #15803d;
}
QPushButton#btn_emergencia {
    background-color: #dc2626;
    color: #ffffff;
    border: none;
    font-weight: 700;
    padding: 9px 16px;
}
QPushButton#btn_emergencia:hover {
    background-color: #b91c1c;
}
QTableWidget {
    background-color: #ffffff;
    alternate-background-color: #fafafa;
    color: #000000;
    border: 1px solid #d0d0d0;
    gridline-color: #e5e5e5;
}
QHeaderView::section {
    background-color: #15558f;
    color: #ffffff;
    padding: 6px 8px;
    border: none;
    border-right: 1px solid #2b6ca3;
    font-weight: 600;
}
"""

def normalizar_nombre(nombre):
    # Compara sin mayusculas ni tildes: 'Joel Torres' == 'joel torres'
    import unicodedata
    texto = unicodedata.normalize("NFKD", nombre.strip().lower())
    return "".join(c for c in texto if not unicodedata.combining(c))


def tiene_descuento(nombre):
    return normalizar_nombre(nombre) in NOMBRES_CON_DESCUENTO


class VentanaAeroChinquihue(QMainWindow):
    def __init__(self, lista_naves):
        super().__init__()
        self.sistema = menu(lista_naves)
        self.naves = [n for n, _ in self.sistema.naves()]
        self.controlador = ControladorAeroChinquihue(self.sistema, self.naves)

        self.setWindowTitle("AeroChinquihue")
        self.resize(1000, 680)
        self.setStyleSheet(ESTILO_BLANCO)

        central = QWidget()
        layout_principal = QVBoxLayout(central)
        layout_principal.setContentsMargins(14, 12, 14, 14)
        layout_principal.setSpacing(10)

        barra_azul = QWidget()
        barra_azul.setStyleSheet("background-color: #15558f; border-radius: 8px; padding: 8px 14px;")
        barra_lay = QHBoxLayout(barra_azul)
        barra_lay.setContentsMargins(10, 4, 10, 4)

        lbl_titulo = QLabel("AeroChinquihue")
        lbl_titulo.setStyleSheet("color: #ffffff; background: transparent; font-size: 16px; font-weight: 700;")
        lbl_base = QLabel(ORIGEN)
        lbl_base.setStyleSheet("color: #ffffff; background: transparent; font-size: 12px;")

        barra_lay.addWidget(lbl_titulo)
        barra_lay.addStretch()
        barra_lay.addWidget(lbl_base)

        self.tabs = QTabWidget()
        layout_principal.addWidget(barra_azul)
        layout_principal.addWidget(self.tabs)
        self.setCentralWidget(central)

        self._armar_reserva()
        self._armar_registros()
        self._armar_contactos()
        self._cargar()

        self._recargar_vuelos_dia()
        self._actualizar_total()
        self._refrescar()

    def _cargar(self):
        try:
            with open(ARCHIVO, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self._guardar()
            return

        self.sistema.registros = data.get("registros", {"vuelos": [], "pasajes": [], "encomiendas": []})
        self.sistema.ocupacion = {}
        for k, v in data.get("ocupacion", {}).items():
            partes = k.split("|")
            if len(partes) == 3:
                self.sistema.ocupacion[(partes[0], partes[1], int(partes[2]))] = (int(v[0]), float(v[1]))

    def _guardar(self):
        data = {
            "registros": self.sistema.registros,
            "ocupacion": {f"{k[0]}|{k[1]}|{k[2]}": [v[0], v[1]] for k, v in self.sistema.ocupacion.items()},
        }
        with open(ARCHIVO, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def closeEvent(self, event):
        self._guardar()
        super().closeEvent(event)

    def _armar_reserva(self):
        tab = QWidget()
        lay = QVBoxLayout(tab)

        g1 = QGroupBox("Día, Nave y Horario")
        f1 = QFormLayout(g1)

        hoy = QDate.currentDate()
        self.fecha_edit = QDateEdit()
        self.fecha_edit.setCalendarPopup(True)
        self.fecha_edit.setDisplayFormat("yyyy-MM-dd")
        self.fecha_edit.setDate(hoy)
        self.fecha_edit.setMinimumDate(hoy)

        self.combo_vuelo = QComboBox()
        self.lbl_destino_fijo = QLabel()
        self.lbl_nave = QLabel()
        self.lbl_espacio = QLabel()

        f1.addRow("Día:", self.fecha_edit)
        f1.addRow("Vuelo fijo:", self.combo_vuelo)
        f1.addRow("Trayecto (solo ida):", self.lbl_destino_fijo)
        f1.addRow("Nave / Capacidad:", self.lbl_nave)
        f1.addRow("Disponible:", self.lbl_espacio)

        g2 = QGroupBox("Destino y Reserva")
        f2 = QFormLayout(g2)
        self.combo_dest = QComboBox()
        self.combo_dest.setObjectName("combo_dest")
        for d, _ in DESTINOS.items():
            tarifa_txt, _, _, _ = self.controlador.calcular_tarifas_y_total(d, True, 1, 1.0)
            self.combo_dest.addItem(f"{d} — {tarifa_txt.split(': ', 1)[-1]}", d)
        self.combo_dest.setEnabled(False)

        self.lbl_tarifa = QLabel()

        fila_tipo = QHBoxLayout()
        self.rb_pasajeros = QRadioButton("Pasaje")
        self.rb_enc = QRadioButton("Encomienda")
        self.rb_pasajeros.setChecked(True)
        fila_tipo.addWidget(self.rb_pasajeros)
        fila_tipo.addWidget(self.rb_enc)
        fila_tipo.addStretch()

        self.spin_pasajeros = QSpinBox()
        self.spin_pasajeros.setRange(1, 50)
        self.spin_pasajeros.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)

        btn_menos_1 = QPushButton("-1")
        btn_menos_1.setObjectName("btn_paso_azul")
        btn_menos_1.setCursor(QCursor(Qt.PointingHandCursor))
        btn_menos_1.clicked.connect(lambda: self.spin_pasajeros.setValue(self.spin_pasajeros.value() - 1))

        btn_mas_1 = QPushButton("+1")
        btn_mas_1.setObjectName("btn_paso_azul")
        btn_mas_1.setCursor(QCursor(Qt.PointingHandCursor))
        btn_mas_1.clicked.connect(lambda: self.spin_pasajeros.setValue(self.spin_pasajeros.value() + 1))

        fila_pasajeros = QHBoxLayout()
        fila_pasajeros.setContentsMargins(0, 0, 0, 0)
        fila_pasajeros.setSpacing(6)
        fila_pasajeros.addWidget(self.spin_pasajeros, 1)
        fila_pasajeros.addWidget(btn_menos_1)
        fila_pasajeros.addWidget(btn_mas_1)

        self.spin_kg = QDoubleSpinBox()
        self.spin_kg.setRange(0.5, 5000.0)
        self.spin_kg.setDecimals(1)
        self.spin_kg.setValue(5.0)
        self.spin_kg.setSuffix(" kg")

        self.txt_rem = QLineEdit()
        self.txt_rem.setPlaceholderText("Nombre del remitente")

        self.lbl_total = QLabel()
        self.lbl_total.setStyleSheet("font-size: 14px; font-weight: bold;")

        self.lbl_pasajeros, self.lbl_kg, self.lbl_rem = QLabel("Pasajeros:"), QLabel("Peso:"), QLabel("Remitente:")

        f2.addRow("Origen:", QLabel(ORIGEN))
        f2.addRow("Destino:", self.combo_dest)
        f2.addRow("Tarifas:", self.lbl_tarifa)
        f2.addRow("Tipo:", fila_tipo)
        f2.addRow(self.lbl_pasajeros, fila_pasajeros)
        f2.addRow(self.lbl_kg, self.spin_kg)
        f2.addRow(self.lbl_rem, self.txt_rem)
        f2.addRow("Total:", self.lbl_total)

        btn_guardar = QPushButton("Confirmar Reserva")
        btn_guardar.setObjectName("btn_confirmar")
        btn_guardar.setMinimumHeight(40)
        btn_guardar.setCursor(QCursor(Qt.PointingHandCursor))

        # Estado de emergencia: 100% de descuento mientras esté activo
        self.lbl_emergencia = QLabel()
        self.lbl_emergencia.setStyleSheet("color: #b00000; font-weight: bold;")
        self.btn_emergencia = QPushButton("Declarar estado de emergencia (100% de descuento)")
        self.btn_emergencia.setObjectName("btn_emergencia")
        self.btn_emergencia.setCursor(QCursor(Qt.PointingHandCursor))
        self.btn_emergencia.clicked.connect(self._alternar_emergencia)

        lay.addWidget(g1)
        lay.addWidget(g2)
        lay.addWidget(btn_guardar)
        lay.addWidget(self.btn_emergencia)
        lay.addWidget(self.lbl_emergencia)
        lay.addStretch()

        self.fecha_edit.dateChanged.connect(self._recargar_vuelos_dia)
        self.combo_vuelo.currentIndexChanged.connect(self._actualizar_vuelo_seleccionado)

        self.combo_dest.currentIndexChanged.connect(self._actualizar_total)
        self.rb_pasajeros.toggled.connect(self._alternar_tipo)
        self.spin_pasajeros.valueChanged.connect(self._actualizar_total)
        self.spin_kg.valueChanged.connect(self._actualizar_total)
        btn_guardar.clicked.connect(self._reservar)

        self._alternar_tipo()
        self._actualizar_emergencia()
        self.tabs.addTab(tab, "Reservar")

    def _armar_registros(self):
        tab = QWidget()
        lay = QVBoxLayout(tab)

        self.t_vuelos = self._tabla(["Día", "Nave", "Origen", "Destino", "Hora", "Estado", "pasajeros Libres", "Kg Libres"])
        self.t_pasajeros = self._tabla(["Día", "Nave", "Pasajeros", "Cant.", "Origen", "Destino", "Hora", "c/u", "Total"])
        self.t_enc = self._tabla(["Día", "Nave", "Remitente", "Kg", "Origen", "Destino", "Hora", "/kg", "Total"])

        for titulo, tabla, fn in [
            ("Vuelos", self.t_vuelos, self._quitar_vuelo),
            ("Pasajes", self.t_pasajeros, self._quitar_pasaje),
            ("Encomiendas", self.t_enc, self._quitar_encomienda),
        ]:
            fila = QHBoxLayout()
            btn = QPushButton(f"Quitar {titulo[:-1]} Seleccionado")
            btn.clicked.connect(fn)
            fila.addWidget(QLabel(f"<b>{titulo}</b>"))
            fila.addStretch()
            fila.addWidget(btn)
            lay.addLayout(fila)
            lay.addWidget(tabla)

        self.tabs.addTab(tab, "Registros")

    def _armar_contactos(self):
        tab = QWidget()
        lay = QVBoxLayout(tab)

        g = QGroupBox("Contacto AeroChinquihue")
        f = QFormLayout(g)

        # Numeros y correo de la aerolinea (inventados para el proyecto)
        self.telefono_fijo = "+56 65 249 3810"
        self.telefono_celular = "+56 9 5389 2674"
        self.correo = "contacto@aerochinquihue.cl"

        f.addRow("Telefono fijo:", QLabel(self.telefono_fijo))

        # El celular es clickeable: pregunta antes de "llamar"
        btn_celular = QPushButton(self.telefono_celular)
        btn_celular.setCursor(QCursor(Qt.PointingHandCursor))
        btn_celular.setStyleSheet("text-align: left; background: transparent; border: none; color: #000000; text-decoration: underline;")
        btn_celular.clicked.connect(self._llamar_celular)
        f.addRow("Celular:", btn_celular)

        f.addRow("Correo:", QLabel(self.correo))
        f.addRow("Direccion:", QLabel("Aerodromo La Paloma, Puerto Montt"))

        lay.addWidget(g)
        lay.addStretch()
        self.tabs.addTab(tab, "Contactos")

    def _llamar_celular(self):
        # Al hacer click en el celular pregunta si desea llamar
        respuesta = QMessageBox.question(
            self, "Llamar", "Desea llamar al " + self.telefono_celular + "?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
        )
        if respuesta == QMessageBox.Yes:
            QMessageBox.information(self, "Llamando", "Llamando al " + self.telefono_celular + " ...")

    def _tabla(self, cols):
        t = QTableWidget(0, len(cols))
        t.setHorizontalHeaderLabels(cols)
        t.horizontalHeader().setStretchLastSection(True)
        t.setEditTriggers(QTableWidget.NoEditTriggers)
        t.setSelectionBehavior(QTableWidget.SelectRows)
        t.setSelectionMode(QTableWidget.SingleSelection)
        return t

    def _fecha(self):
        return self.fecha_edit.date().toString("yyyy-MM-dd")
        
    def _alternar_tipo(self):
        es_pasajeros = self.rb_pasajeros.isChecked()
        for w in (self.lbl_pasajeros, self.spin_pasajeros):
            w.setVisible(es_pasajeros)
        for w in (self.lbl_kg, self.spin_kg, self.lbl_rem, self.txt_rem):
            w.setVisible(not es_pasajeros)
        self._actualizar_total()

    def _alternar_emergencia(self):
        # El gerente declara o levanta el estado de emergencia
        self.sistema.emergencia = not self.sistema.emergencia
        self._actualizar_emergencia()

    def _actualizar_emergencia(self):
        if self.sistema.emergencia:
            self.lbl_emergencia.setText(">>> ESTADO DE EMERGENCIA ACTIVO: pasajes y encomiendas con 100% de descuento <<<")
            self.btn_emergencia.setText("Levantar estado de emergencia")
        else:
            self.lbl_emergencia.setText("")
            self.btn_emergencia.setText("Declarar estado de emergencia (100% de descuento)")
        self._actualizar_total()
   
    def _refrescar(self):
        r = self.sistema.registros
        self._llenar_tabla(self.t_vuelos, [
            [v.get("fecha", ""), v.get("nave", ""), v.get("origen", ""), v.get("destino", ""),
             v.get("hora", ""), "LLENO" if v.get("lleno") else "Disponible",
             str(v.get("pasajeros_libre", "")), str(v.get("peso_libre_kg", ""))]
            for v in r["vuelos"]
        ])
        self._llenar_tabla(self.t_pasajeros, [
            [p.get("fecha", ""), p.get("nave", ""), p.get("pasajero", ""), str(p.get("cantidad", "")),
             p.get("origen", ""), p.get("destino", ""), p.get("hora", ""),
             clp(p.get("precio_unitario", 0)), clp(p.get("total", 0))]
            for p in r["pasajes"]
        ])
        self._llenar_tabla(self.t_enc, [
            [e.get("fecha", ""), e.get("nave", ""), e.get("remitente", ""), str(e.get("peso_kg", "")),
             e.get("origen", ""), e.get("destino", ""), e.get("hora", ""),
             clp(e.get("precio_por_kg", 0)), clp(e.get("total", 0))]
            for e in r["encomiendas"]
        ])

    def _llenar_tabla(self, tabla, filas):
        tabla.setRowCount(len(filas))
        for i, fila in enumerate(filas):
            for j, val in enumerate(fila):
                tabla.setItem(i, j, QTableWidgetItem(val))

    def _vuelo_actual(self):
        vuelos = self.controlador.vuelos_del_dia(self.fecha_edit.date().dayOfWeek())
        if not vuelos:
            return None
        i = self.combo_vuelo.currentIndex()
        return vuelos[i] if 0 <= i < len(vuelos) else vuelos[0]

    def _recargar_vuelos_dia(self):
        fecha = self._fecha()
        vuelos = self.controlador.vuelos_del_dia(self.fecha_edit.date().dayOfWeek())
        idx = max(0, self.combo_vuelo.currentIndex())

        self.combo_vuelo.blockSignals(True)
        self.combo_vuelo.clear()
        for v in vuelos:
            nave = self.controlador.nave_por_modelo(v["nave"])
            h = v["hora"]
            estado = self.controlador.estado_txt(fecha, nave, h) if nave else ""
            self.combo_vuelo.addItem(
                f"{h:02d}:00 | [{v['codigo']}] {ORIGEN} -> {v['destino']} ({v['nave']}) — {estado}"
            )
        self.combo_vuelo.setCurrentIndex(min(idx, max(0, len(vuelos) - 1)))
        self.combo_vuelo.blockSignals(False)
        self._actualizar_vuelo_seleccionado()

    def _actualizar_vuelo_seleccionado(self):
        vuelo = self._vuelo_actual()
        if not vuelo:
            return
        nave = self.controlador.nave_por_modelo(vuelo["nave"])
        fecha = self._fecha()
        h = vuelo["hora"]

        self.lbl_destino_fijo.setText(f"{vuelo['origen']} -> {vuelo['destino']} (Código {vuelo['codigo']} · Solo ida)")
        idx_dest = self.combo_dest.findData(vuelo["destino"])
        if idx_dest >= 0:
            self.combo_dest.blockSignals(True)
            self.combo_dest.setCurrentIndex(idx_dest)
            self.combo_dest.blockSignals(False)

        if nave:
            self.lbl_nave.setText(f"{nave.modelo} — Máx {nave.capacidad} pasajeros / {nave.peso_kg} kg")
            self.spin_pasajeros.setMaximum(nave.capacidad)
            self.spin_kg.setMaximum(float(nave.peso_kg))
            self.lbl_espacio.setText(self.controlador.estado_txt(fecha, nave, h))
        self._actualizar_total()

    def _actualizar_total(self):
        vuelo = self._vuelo_actual()
        if not vuelo or vuelo["destino"] not in DESTINOS:
            return
        tarifa_txt, total_txt, _, _ = self.controlador.calcular_tarifas_y_total(
            vuelo["destino"],
            self.rb_pasajeros.isChecked(),
            self.spin_pasajeros.value(),
            self.spin_kg.value(),
        )
        self.lbl_tarifa.setText(tarifa_txt)
        self.lbl_total.setText(total_txt)

    def _reservar(self):
        vuelo = self._vuelo_actual()
        if not vuelo:
            return
        nave = self.controlador.nave_por_modelo(vuelo["nave"])
        if not nave:
            QMessageBox.warning(self, "Error", "No se encontró la nave asignada al vuelo.")
            return

        fecha = self._fecha()
        h = vuelo["hora"]
        hs = f"{h:02d}:00"
        pl, kl = self.controlador.libre(fecha, nave, h)
        if pl <= 0 or kl <= 0:
            QMessageBox.warning(self, "Lleno", "Ese vuelo está lleno, elija otro horario o día.")
            return

        pasajeros_act, kg_act = self.sistema.ocupacion.get((fecha, nave.modelo, h), (0, 0.0))

        if self.rb_pasajeros.isChecked():
            cant = self.spin_pasajeros.value()
            if pasajeros_act + cant > nave.capacidad:
                QMessageBox.warning(self, "Sin cupo", self.controlador.estado_txt(fecha, nave, h))
                return
            nombres = []
            for i in range(1, cant + 1):
                nom, ok = QInputDialog.getText(self, "Pasajero", f"Nombre pasajero {i} de {cant}:")
                if not ok:
                    return
                nombres.append(nom.strip() or f"Pasajero {i}")
            self.controlador.registrar_pasaje(fecha, vuelo, nave, nombres, tiene_descuento)
        else:
            peso = round(self.spin_kg.value(), 2)
            if kg_act + peso > nave.peso_kg:
                QMessageBox.warning(self, "Sin peso", self.controlador.estado_txt(fecha, nave, h))
                return
            rem = self.txt_rem.text().strip() or "Remitente"
            self.controlador.registrar_encomienda(fecha, vuelo, nave, rem, peso, tiene_descuento)
            self.txt_rem.clear()

        self._guardar()
        self._recargar_vuelos_dia()
        self._refrescar()
        QMessageBox.information(
            self, "Guardado", f"Reserva guardada ({fecha} {hs}).\n{self.controlador.estado_txt(fecha, nave, h)}"
        )

    def _quitar_vuelo(self):
        self.controlador.quitar_vuelo(self.t_vuelos.currentRow())
        self._guardar()
        self._refrescar()

    def _quitar_pasaje(self):
        self.controlador.quitar_pasaje(self.t_pasajeros.currentRow())
        self._guardar()
        self._recargar_vuelos_dia()
        self._refrescar()

    def _quitar_encomienda(self):
        self.controlador.quitar_encomienda(self.t_enc.currentRow())
        self._guardar()
        self._recargar_vuelos_dia()
        self._refrescar()