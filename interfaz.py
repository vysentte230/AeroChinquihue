import json
from PySide6.QtCore import QDate, Qt
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import (
    QComboBox, QDateEdit, QDoubleSpinBox, QFormLayout, QGroupBox, QHBoxLayout,
    QInputDialog, QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton,
    QRadioButton, QSpinBox, QTabWidget, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QWidget,
)
from menu import DESTINOS, HORARIOS, ORIGEN, clp, menu, vuelos_fijos_dia

ARCHIVO = "registros.json"
IVA = 1.19  # factor aplicado a pasajes y encomiendas
DESCUENTO_ESPECIAL = 0.9  # 10% de descuento para nombres autorizados
NOMBRES_CON_DESCUENTO = {
    "jeremias tapia", "brayan martinez", "vicente vargas",
    "matias riquelme", "jose menares", "joel torres",
}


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

        self.setWindowTitle("AeroChinquihue")
        self.resize(980, 660)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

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
        for d, (pb, pk) in DESTINOS.items():
            pb_iva = round(pb * IVA)
            pk_iva = round(pk * IVA)
            self.combo_dest.addItem(
                f"{d} — Boleto {clp(pb_iva)} | Encomienda {clp(pk_iva)}/kg (IVA incl.)",
                d,
            )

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
        f2.addRow(self.lbl_pasajeros, self.spin_pasajeros)
        f2.addRow(self.lbl_kg, self.spin_kg)
        f2.addRow(self.lbl_rem, self.txt_rem)
        f2.addRow("Total:", self.lbl_total)

        btn_guardar = QPushButton("Confirmar Reserva")
        btn_guardar.setMinimumHeight(38)

        # Estado de emergencia: 100% de descuento mientras esté activo
        self.lbl_emergencia = QLabel()
        self.lbl_emergencia.setStyleSheet("color: #b00000; font-weight: bold;")
        self.btn_emergencia = QPushButton("Declarar estado de emergencia (100% de descuento)")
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
        self.telefono_celular = "+56 9 8412 7635"
        self.correo = "contacto@aerochinquihue.cl"

        f.addRow("Telefono fijo:", QLabel(self.telefono_fijo))

        # El celular es clickeable: pregunta antes de "llamar"
        btn_celular = QPushButton(self.telefono_celular)
        btn_celular.setCursor(QCursor(Qt.PointingHandCursor))
        btn_celular.setStyleSheet("text-align: left; border: none; color: #0055aa; text-decoration: underline;")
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

    def _nave(self):
        return self.naves[self.combo_nave.currentIndex()]

    def _hora_base(self):
        i = self.combo_hora.currentIndex()
        return HORARIOS[i] if 0 <= i < len(HORARIOS) else HORARIOS[0]

    def _libre(self, fecha, nave, h):
        pasajeros, kg = self.sistema.ocupacion.get((fecha, nave.modelo, h), (0, 0.0))
        return max(0, nave.capacidad - pasajeros), round(max(0.0, nave.peso_kg - kg), 2)

    def _estado_txt(self, fecha, nave, h):
        pl, kl = self._libre(fecha, nave, h)
        base = f"Libre: {pl} pasajeros | {kl} kg"
        if pl <= 0 and kl <= 0:
            return f"{base} [LLENO]"
        if pl <= 0:
            return f"{base} [LLENO pasajeros]"
        if kl <= 0:
            return f"{base} [LLENO kg]"
        return base

    def _recargar_vuelos_dia(self):
        fecha = self._fecha()
        vuelos = self._vuelos_del_dia()
        idx = max(0, self.combo_vuelo.currentIndex())

        self.combo_vuelo.blockSignals(True)
        self.combo_vuelo.clear()
        for v in vuelos:
            nave = self._nave_por_modelo(v["nave"])
            h = v["hora"]
            estado = self._estado_txt(fecha, nave, h) if nave else ""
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
        nave = self._nave_por_modelo(vuelo["nave"])
        fecha = self._fecha()
        h = vuelo["hora"]

        self.lbl_destino_fijo.setText(f"{vuelo['origen']} -> {vuelo['destino']} (Código {vuelo['codigo']} · Solo ida)")
        if nave:
            self.lbl_nave.setText(f"{nave.modelo} — Máx {nave.capacidad} pasajeros / {nave.peso_kg} kg")
            self.spin_pasajeros.setMaximum(nave.capacidad)
            self.spin_kg.setMaximum(float(nave.peso_kg))
            self.lbl_espacio.setText(self._estado_txt(fecha, nave, h))
        self._actualizar_total()
        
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

    def _actualizar_total(self):
        vuelo = self._vuelo_actual()
        if not vuelo:
            return
        dest = vuelo["destino"]
        pb, pk = DESTINOS[dest]
        pb_iva, pk_iva = round(pb * IVA), round(pk * IVA)
        self.lbl_tarifa.setText(f"{dest}: Boleto {clp(pb_iva)} | Encomienda {clp(pk_iva)}/kg (IVA incl.)")
        if self.sistema.emergencia:
            self.lbl_total.setText("GRATIS (estado de emergencia: 100% de descuento)")
            return
        if self.rb_pasajeros.isChecked():
            c = self.spin_pasajeros.value()
            self.lbl_total.setText(f"{clp(pb_iva * c)} ({clp(pb_iva)} x {c})")
        else:
            kg = self.spin_kg.value()
            self.lbl_total.setText(f"{clp(int(pk_iva * kg))} ({clp(pk_iva)}/kg x {kg} kg)")

    def _reservar(self):

        vuelo = self._vuelo_actual()
        if not vuelo:
            return
        nave = self._nave_por_modelo(vuelo["nave"])
        if not nave:
            QMessageBox.warning(self, "Error", "No se encontró la nave asignada al vuelo.")
            return

        fecha = self._fecha()
        h = vuelo["hora"]
        dest = vuelo["destino"]
        codigo = vuelo["codigo"]
                
        pl, kl = self._libre(fecha, nave, h)
        if pl <= 0 or kl <= 0:
            QMessageBox.warning(self, "Lleno", "Ese vuelo está lleno, elija otro horario o día.")
            return

        clave = (fecha, nave.modelo, h)
        pasajeros_act, kg_act = self.sistema.ocupacion.get(clave, (0, 0.0))
        hs = f"{h:02d}:00"
        pb, pk = DESTINOS[dest]
        pb_iva, pk_iva = round(pb * IVA), round(pk * IVA)

        if self.rb_pasajeros.isChecked():
            cant = self.spin_pasajeros.value()
            if pasajeros_act + cant > nave.capacidad:
                QMessageBox.warning(self, "Sin cupo", self._estado_txt(fecha, nave, h))
                return
            nombres = []
            for i in range(1, cant + 1):
                nom, ok = QInputDialog.getText(self, "Pasajero", f"Nombre pasajero {i} de {cant}:")
                if not ok:
                    return
                nombres.append(nom.strip() or f"Pasajero {i}")

            self.sistema.ocupacion[clave] = (pasajeros_act + cant, kg_act)
            # Precio por pasajero: 10% de descuento a los nombres autorizados
            precios = [round(pb_iva * DESCUENTO_ESPECIAL) if tiene_descuento(n) else pb_iva for n in nombres]
            total = 0 if self.sistema.emergencia else sum(precios)
            con_descuento = [n for n in nombres if tiene_descuento(n)]
            self.sistema.registros["pasajes"].append({
                "fecha": fecha, "nave": nave.modelo, "pasajeros": nombres, "pasajero": ", ".join(nombres),
                "origen": ORIGEN, "destino": dest, "hora_base": h, "hora": hs,
                "cantidad": cant, "precio_unitario": pb_iva, "total": total,
                "descuento": con_descuento,
            })
        else:
            peso = round(self.spin_kg.value(), 2)
            if kg_act + peso > nave.peso_kg:
                QMessageBox.warning(self, "Sin peso", self._estado_txt(fecha, nave, h))
                return
            rem = self.txt_rem.text().strip() or "Remitente"
            # 10% de descuento si el remitente está autorizado
            total_enc = int(pk_iva * peso)
            if tiene_descuento(rem):
                total_enc = round(total_enc * DESCUENTO_ESPECIAL)
            self.sistema.ocupacion[clave] = (pasajeros_act, round(kg_act + peso, 2))
            self.sistema.registros["encomiendas"].append({
                "fecha": fecha, "nave": nave.modelo, "remitente": rem,
                "origen": ORIGEN, "destino": dest, "hora_base": h, "hora": hs,
                "peso_kg": peso, "precio_por_kg": pk_iva, "total": 0 if self.sistema.emergencia else total_enc,
                "descuento": [rem] if tiene_descuento(rem) else [],
            })
            self.txt_rem.clear()

        npl, nkl = self._libre(fecha, nave, h)
        self.sistema.registros["vuelos"].append({
            "fecha": fecha, "nave": nave.modelo, "origen": ORIGEN, "destino": dest,
            "hora_base": h, "hora": hs, "pasajeros_libre": npl, "peso_libre_kg": nkl,
            "lleno": npl <= 0 or nkl <= 0,
        })

        self._guardar()
        self._recargar_vuelos_dia()
        self._refrescar()
        QMessageBox.information(self, "Guardado", f"Reserva guardada ({fecha} {hs}).\n{self._estado_txt(fecha, nave, h)}")

    def _recalcular_vuelos(self):
        naves_map = {n.modelo: n for n in self.naves}
        for v in self.sistema.registros["vuelos"]:
            n = naves_map.get(v.get("nave"))
            f, h = v.get("fecha"), v.get("hora_base")
            if n and f and h is not None:
                # Los vuelos son fijos: al vaciarse NO se eliminan, solo se libera su cupo
                pl, kl = self._libre(f, n, h)
                v.update({"pasajeros_libre": pl, "peso_libre_kg": kl, "lleno": pl <= 0 or kl <= 0})

    def _quitar_vuelo(self):
        fila = self.t_vuelos.currentRow()
        vuelos = self.sistema.registros["vuelos"]
        if 0 <= fila < len(vuelos):
            vuelos.pop(fila)
            self._guardar()
            self._refrescar()

    def _quitar_pasaje(self):
        fila = self.t_pasajeros.currentRow()
        pasajes = self.sistema.registros["pasajes"]
        if 0 <= fila < len(pasajes):
            reg = pasajes.pop(fila)
            c = (reg.get("fecha"), reg.get("nave"), reg.get("hora_base"))
            if c in self.sistema.ocupacion:
                pasajeros, kg = self.sistema.ocupacion[c]
                self.sistema.ocupacion[c] = (max(0, pasajeros - int(reg.get("cantidad", 0))), kg)
            self._recalcular_vuelos()
            self._guardar()
            self._recargar_vuelos_dia()
            self._refrescar()

    def _quitar_encomienda(self):
        fila = self.t_enc.currentRow()
        encs = self.sistema.registros["encomiendas"]
        if 0 <= fila < len(encs):
            reg = encs.pop(fila)
            c = (reg.get("fecha"), reg.get("nave"), reg.get("hora_base"))
            if c in self.sistema.ocupacion:
                pasajeros, kg = self.sistema.ocupacion[c]
                self.sistema.ocupacion[c] = (pasajeros, round(max(0.0, kg - float(reg.get("peso_kg", 0.0))), 2))
            self._recalcular_vuelos()
            self._guardar()
            self._recargar_vuelos_dia()
            self._refrescar()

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

    def _vuelos_del_dia(self):
       return vuelos_fijos_dia(self.fecha_edit.date().dayOfWeek())

    def _vuelo_actual(self):
        vuelos = self._vuelos_del_dia()
        if not vuelos:
            return None
        i = self.combo_vuelo.currentIndex()
        return vuelos[i] if 0 <= i < len(vuelos) else vuelos[0]

    def _nave_por_modelo(self, modelo):
        for n in self.naves:
            if n.modelo.strip().lower() == modelo.strip().lower():
                return n
        return self.naves[0] if self.naves else None