from menu import DESTINOS, IVA, DESCUENTO_ESPECIAL, ORIGEN, clp, vuelos_fijos_dia


class ControladorAeroChinquihue:
    def __init__(self, sistema, naves):
        self.sistema = sistema
        self.naves = naves

    def vuelos_del_dia(self, dia_semana: int):
        return vuelos_fijos_dia(dia_semana)

    def nave_por_modelo(self, modelo: str):
        for n in self.naves:
            if n.modelo.strip().lower() == modelo.strip().lower():
                return n
        return self.naves[0] if self.naves else None

    def libre(self, fecha: str, nave, h: int):
        pasajeros, kg = self.sistema.ocupacion.get((fecha, nave.modelo, h), (0, 0.0))
        return max(0, nave.capacidad - pasajeros), round(max(0.0, nave.peso_kg - kg), 2)

    def estado_txt(self, fecha: str, nave, h: int) -> str:
        pl, kl = self.libre(fecha, nave, h)
        base = f"Libre: {pl} pasajeros | {kl} kg"
        if pl <= 0 and kl <= 0:
            return f"{base} [LLENO]"
        if pl <= 0:
            return f"{base} [LLENO pasajeros]"
        if kl <= 0:
            return f"{base} [LLENO kg]"
        return base

    def calcular_tarifas_y_total(self, dest: str, es_pasajero: bool, cantidad: int, peso_kg: float):
        pb, pk = DESTINOS[dest]
        pb_iva, pk_iva = round(pb * IVA), round(pk * IVA)
        tarifa_txt = f"{dest}: Boleto {clp(pb_iva)} | Encomienda {clp(pk_iva)}/kg (IVA incl.)"

        if self.sistema.emergencia:
            return tarifa_txt, "GRATIS (estado de emergencia: 100% de descuento)", pb_iva, pk_iva

        if es_pasajero:
            total_txt = f"{clp(pb_iva * cantidad)} ({clp(pb_iva)} x {cantidad})"
        else:
            total_txt = f"{clp(int(pk_iva * peso_kg))} ({clp(pk_iva)}/kg x {peso_kg} kg)"
        return tarifa_txt, total_txt, pb_iva, pk_iva

    def registrar_pasaje(self, fecha: str, vuelo: dict, nave, nombres: list, fn_descuento):
        h = vuelo["hora"]
        dest = vuelo["destino"]
        hs = f"{h:02d}:00"
        clave = (fecha, nave.modelo, h)
        pasajeros_act, kg_act = self.sistema.ocupacion.get(clave, (0, 0.0))

        _, _, pb_iva, _ = self.calcular_tarifas_y_total(dest, True, len(nombres), 0.0)
        precios = [round(pb_iva * DESCUENTO_ESPECIAL) if fn_descuento(n) else pb_iva for n in nombres]
        total = 0 if self.sistema.emergencia else sum(precios)
        con_descuento = [n for n in nombres if fn_descuento(n)]

        self.sistema.ocupacion[clave] = (pasajeros_act + len(nombres), kg_act)
        self.sistema.registros["pasajes"].append({
            "fecha": fecha,
            "nave": nave.modelo,
            "pasajeros": nombres,
            "pasajero": ", ".join(nombres),
            "origen": ORIGEN,
            "destino": dest,
            "hora_base": h,
            "hora": hs,
            "cantidad": len(nombres),
            "precio_unitario": pb_iva,
            "total": total,
            "descuento": con_descuento,
        })
        self._sincronizar_vuelo(fecha, vuelo, nave)

    def registrar_encomienda(self, fecha: str, vuelo: dict, nave, rem: str, peso: float, fn_descuento):
        h = vuelo["hora"]
        dest = vuelo["destino"]
        hs = f"{h:02d}:00"
        clave = (fecha, nave.modelo, h)
        pasajeros_act, kg_act = self.sistema.ocupacion.get(clave, (0, 0.0))

        _, _, _, pk_iva = self.calcular_tarifas_y_total(dest, False, 1, peso)
        total_enc = int(pk_iva * peso)
        if fn_descuento(rem):
            total_enc = round(total_enc * DESCUENTO_ESPECIAL)

        self.sistema.ocupacion[clave] = (pasajeros_act, round(kg_act + peso, 2))
        self.sistema.registros["encomiendas"].append({
            "fecha": fecha,
            "nave": nave.modelo,
            "remitente": rem,
            "origen": ORIGEN,
            "destino": dest,
            "hora_base": h,
            "hora": hs,
            "peso_kg": peso,
            "precio_por_kg": pk_iva,
            "total": 0 if self.sistema.emergencia else total_enc,
            "descuento": [rem] if fn_descuento(rem) else [],
        })
        self._sincronizar_vuelo(fecha, vuelo, nave)

    def _sincronizar_vuelo(self, fecha: str, vuelo: dict, nave):
        h = vuelo["hora"]
        dest = vuelo["destino"]
        hs = f"{h:02d}:00"
        npl, nkl = self.libre(fecha, nave, h)

        vuelo_existente = next(
            (
                v for v in self.sistema.registros["vuelos"]
                if v.get("fecha") == fecha
                and v.get("nave") == nave.modelo
                and v.get("hora_base") == h
                and v.get("destino") == dest
            ),
            None,
        )
        datos_vuelo = {
            "fecha": fecha,
            "nave": nave.modelo,
            "origen": ORIGEN,
            "destino": dest,
            "hora_base": h,
            "hora": hs,
            "codigo": vuelo["codigo"],
            "solo_ida": True,
            "pasajeros_libre": npl,
            "peso_libre_kg": nkl,
            "lleno": npl <= 0 or nkl <= 0,
        }
        if vuelo_existente is not None:
            vuelo_existente.update(datos_vuelo)
        else:
            self.sistema.registros["vuelos"].append(datos_vuelo)

    def recalcular_vuelos(self):
        naves_map = {n.modelo: n for n in self.naves}
        for v in self.sistema.registros["vuelos"]:
            n = naves_map.get(v.get("nave"))
            f, h = v.get("fecha"), v.get("hora_base")
            if n and f and h is not None:
                pl, kl = self.libre(f, n, h)
                v.update({"pasajeros_libre": pl, "peso_libre_kg": kl, "lleno": pl <= 0 or kl <= 0})

    def quitar_vuelo(self, fila: int):
        vuelos = self.sistema.registros["vuelos"]
        if 0 <= fila < len(vuelos):
            vuelos.pop(fila)

    def quitar_pasaje(self, fila: int):
        pasajes = self.sistema.registros["pasajes"]
        if 0 <= fila < len(pasajes):
            reg = pasajes.pop(fila)
            c = (reg.get("fecha"), reg.get("nave"), reg.get("hora_base"))
            if c in self.sistema.ocupacion:
                pasajeros, kg = self.sistema.ocupacion[c]
                self.sistema.ocupacion[c] = (max(0, pasajeros - int(reg.get("cantidad", 0))), kg)
            self.recalcular_vuelos()

    def quitar_encomienda(self, fila: int):
        encs = self.sistema.registros["encomiendas"]
        if 0 <= fila < len(encs):
            reg = encs.pop(fila)
            c = (reg.get("fecha"), reg.get("nave"), reg.get("hora_base"))
            if c in self.sistema.ocupacion:
                pasajeros, kg = self.sistema.ocupacion[c]
                self.sistema.ocupacion[c] = (pasajeros, round(max(0.0, kg - float(reg.get("peso_kg", 0.0))), 2))
            self.recalcular_vuelos()