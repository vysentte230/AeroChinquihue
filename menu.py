import json
import random

DESTINOS = {
    "Cochamó": (20000, 5000), "Puelo Bajo": (20000, 5000), "Contao": (20000, 5000),
    "Rio Negro": (25000, 6000), "Pupelde": (25000, 6000),
    "Chepu": (30000, 8000), "Ayacara": (30000, 8000),
    "Pillán": (40000, 12000), "Reñihue": (40000, 12000), "Isla Quenac": (40000, 12000), "Palqui": (40000, 12000),
    "Chaitén": (50000, 15000), "Santa Bárbara": (50000, 15000),
}

HORARIOS = [8, 9, 11, 14, 17]
ORIGEN = "Aeródromo La Paloma"
clp = lambda n: f"${n:,}".replace(",", ".") # type: ignore
IVA = 1.19
DESCUENTO_ESPECIAL = 0.9

class menu:# type: ignore
    def __init__(self, lista): # type: ignore
        self.lista = lista
        self.registros = {"vuelos": [], "pasajes": [], "encomiendas": []}
        self.ocupacion = {}
        self.min_atraso = {}
        self.clima_listo = False
        self.emergencia = False  # al declararse, pasajes y encomiendas van con 100% de descuento

    def guardar(self):
        with open("registros.json", "w", encoding="utf-8") as f:
            json.dump(self.registros, f, ensure_ascii=False, indent=2)

    def naves(self):
        res, act, pos = [], self.lista.cabeza, 1
        while act:
            res.append((act.dato, pos))
            act, pos = act.siguiente, pos + 1
        return res

    def hora_txt(self, h_base, extra):
        m = h_base * 60 + extra
        hs = f"{(m // 60) % 24:02d}:{m % 60:02d}"
        return f"{hs} (antes {h_base:02d}:00)" if extra > 0 else hs

    def libre(self, nave, h_base, fecha=None):
        clave = (fecha, nave.modelo, h_base) if fecha else (nave.modelo, h_base)
        pasajeros, kg = self.ocupacion.get(clave, (0, 0.0))
        return max(0, nave.capacidad - pasajeros), round(max(0.0, nave.peso_kg - kg), 2)

    def estado_txt(self, nave, h_base, fecha=None):
        pl, kl = self.libre(nave, h_base, fecha)
        txt = f"Queda espacio: {pl} pasajeros | {kl} kg"
        if pl <= 0 and kl <= 0:
            return f"{txt} [LLENO por pasajeros y peso]"
        if pl <= 0:
            return f"{txt} [LLENO por pasajeros]"
        if kl <= 0:
            return f"{txt} [LLENO por peso]"
        return txt
    
    def aplicar_clima(self, h_base):
        # Los horarios pueden variar por condiciones atmosféricas o temas logísticos:
        # se asigna un atraso aleatorio (en minutos) a cada vuelo, una sola vez
        if self.clima_listo:
            return
        for nave, _ in self.naves():
            for h in HORARIOS:
                self.min_atraso[(nave.modelo, h)] = random.choice([0, 0, 0, 5, 10, 15, 20, 30])
        self.clima_listo = True

    def mostrar_menu(self):
        while True:
            print("\n--- Menú Principal ---")
            if self.emergencia:
                print(">>> ESTADO DE EMERGENCIA ACTIVO: 100% de descuento en pasajes y encomiendas <<<")
            print("1. Elegir primera nave\n2. Elegir segunda nave\n3. Elegir tercera nave\n4. Ver registros guardados\n5. Declarar estado de emergencia (100% de descuento)\n6. Levantar estado de emergencia\n7. Salir")
            op = input("Seleccione una opción: ").strip()
            if op in ("1", "2", "3"):
                self.elegir_nave(int(op))
            elif op == "4":
                self.ver_registros()
            elif op == "5":
                self.emergencia = True
                print("Estado de emergencia DECLARADO: los pasajes y encomiendas se otorgan con 100% de descuento.")
            elif op == "6":
                self.emergencia = False
                print("Estado de emergencia LEVANTADO: se cobra con normalidad.")
            elif op == "7":
                print("Gracias por usar el sistema de AeroChinquihue.")
                return
            else:
                print("Opción inválida.")

    def elegir_nave(self, num):
        encontrados = [n for n, i in self.naves() if i == num]
        if not encontrados:
            return
        nave = encontrados[0]
        print(f"\nNave: {nave.modelo} | Capacidad: {nave.capacidad} personas | Carga máx: {nave.peso_kg} kg")
        print("1. Aceptar esta nave\n2. Ver otras naves (volver al menú)")
        if input("Seleccione una opción: ").strip() != "1":
            return

        while True:
            print(f"\nHorarios disponibles para nave {nave.modelo}:")
            for i, h in enumerate(HORARIOS, 1):
                hs = self.hora_txt(h, self.min_atraso.get((nave.modelo, h), 0))
                print(f"{i}. {hs} - {self.estado_txt(nave, h)}")
            print(f"{len(HORARIOS) + 1}. Volver al menú")
            sel = input("Elija un horario: ").strip()
            if not sel.isdigit() or int(sel) == len(HORARIOS) + 1:
                return
            if not (1 <= int(sel) <= len(HORARIOS)):
                print("Horario inválido.")
                continue

            h_base = HORARIOS[int(sel) - 1]
            self.aplicar_clima(h_base)
            pl, kl = self.libre(nave, h_base)
            if pl <= 0 or kl <= 0:
                print(f"el vueo esta lleno porfavor escoja otro horario o otro vuelo disponible ({self.estado_txt(nave, h_base)})")
                continue

            dests = list(DESTINOS.keys())
            print(f"\nDestinos desde {ORIGEN} (precios por persona / por kg):")
            for i, d in enumerate(dests, 1):
                pb, pk = DESTINOS[d]
                print(f"{i}. {d} -> Boleto: {clp(pb)} c/u | Encomienda: {clp(pk)} por kg")
            sd = input("Elija un destino: ").strip()
            if not sd.isdigit() or not (1 <= int(sd) <= len(dests)):
                print("Destino inválido.")
                continue

            dest = dests[int(sd) - 1]
            pb, pk = DESTINOS[dest]
            hs = self.hora_txt(h_base, self.min_atraso.get((nave.modelo, h_base), 0))
            print(f"\nTrayecto: {ORIGEN} -> {dest} | Salida: {hs}")
            print(f"Tarifas: Boleto {clp(pb)} c/u | Encomienda {clp(pk)} por kg")
            print(f"1. Viajar (boleto: {clp(pb)} c/u)\n2. Dejar encomienda ({clp(pk)} por kg)\n3. Cambiar horario / nave")
            tipo = input("Seleccione una opción: ").strip()
            if tipo == "1" and self.reservar_pasaje(nave, h_base, dest):
                return
            if tipo == "2" and self.enviar_encomienda(nave, h_base, dest):
                return
            if tipo == "3":
                return
                
    def _add_vuelo(self, nave, h_base, hs, dest):
        pl, kl = self.libre(nave, h_base)
        self.registros["vuelos"].append({
            "nave": nave.modelo, "origen": ORIGEN, "destino": dest,
            "hora_base": h_base, "hora": hs, "pasajeros_libre": pl, "peso_libre_kg": kl,
            "lleno": pl <= 0 or kl <= 0,
        })

    def reservar_pasaje(self, nave, h_base, dest):
        pb = DESTINOS[dest][0]
        print(f"Precio del boleto a {dest}: {clp(pb)} por pasajero.")
        try:
            cant = int(input("Cantidad de pasajeros: ").strip())
        except ValueError:
            print("Número inválido.")
            return False
        if cant <= 0:
            return False
        c = (nave.modelo, h_base)
        pasajeros, kg = self.ocupacion.get(c, (0, 0.0))
        if pasajeros + cant > nave.capacidad:
            print(f"el vueo esta lleno porfavor escoja otro horario o otro vuelo disponible ({self.estado_txt(nave, h_base)})")
            return False
        nombres = [input(f"Nombre del pasajero {i}: ").strip() or f"Pasajero {i}" for i in range(1, cant + 1)]
        hs = self.hora_txt(h_base, self.min_atraso.get(c, 0))
        total = pb * cant
        if self.emergencia:
            total = 0  # estado de emergencia: se obvia el pago
        self.ocupacion[c] = (pasajeros + cant, kg)
        self._add_vuelo(nave, h_base, hs, dest)
        self.registros["pasajes"].append({
            "nave": nave.modelo, "pasajeros": nombres, "pasajero": ", ".join(nombres),
            "origen": ORIGEN, "destino": dest, "hora_base": h_base, "hora": hs,
            "cantidad": cant, "precio_unitario": pb, "total": total,
        })
        self.guardar()
        print(f"Guardado: {', '.join(nombres)} ({ORIGEN} -> {dest}, {hs}). Boleto: {clp(pb)} x {cant} = {clp(total)}.")
        print(self.estado_txt(nave, h_base))
        return True

    def enviar_encomienda(self, nave, h_base, dest):
        pk = DESTINOS[dest][1]
        print(f"Precio de encomienda a {dest}: {clp(pk)} por kg.")
        try:
            peso = float(input("Peso de la encomienda (kg): ").strip())
        except ValueError:
            print("Peso inválido.")
            return False
        if peso <= 0:
            return False
        c = (nave.modelo, h_base)
        pasajeros, kg = self.ocupacion.get(c, (0, 0.0))
        if kg + peso > nave.peso_kg:
            print(f"el vueo esta lleno porfavor escoja otro horario o otro vuelo disponible ({self.estado_txt(nave, h_base)})")
            return False
        rem = input("Nombre de quien deja la encomienda: ").strip() or "Remitente"
        hs = self.hora_txt(h_base, self.min_atraso.get(c, 0))
        total = int(pk * peso)
        if self.emergencia:
            total = 0  # estado de emergencia: se obvia el pago
        self.ocupacion[c] = (pasajeros, round(kg + peso, 2))
        self._add_vuelo(nave, h_base, hs, dest)
        self.registros["encomiendas"].append({
            "nave": nave.modelo, "remitente": rem, "origen": ORIGEN, "destino": dest,
            "hora_base": h_base, "hora": hs, "peso_kg": peso, "precio_por_kg": pk, "total": total,
        })
        self.guardar()
        print(f"Guardado: encomienda de {rem} ({peso} kg, {ORIGEN} -> {dest}, {hs}). Tarifa: {clp(pk)}/kg x {peso} kg = {clp(total)}.")
        print(self.estado_txt(nave, h_base))
        return True

    def ver_registros(self):
        print("\n VUELOS ")
        for i, v in enumerate(self.registros["vuelos"], 1):
            print(f"{i}. Nave: {v.get('nave')} | {v.get('origen')} -> {v.get('destino')} | {v.get('hora')} | {'LLENO' if v.get('lleno') else 'Disponible'} | Libre: {v.get('pasajeros_libre')} pasajeros / {v.get('peso_libre_kg')} kg")
        print("\n PASAJES ")
        for i, p in enumerate(self.registros["pasajes"], 1):
            print(f"{i}. Nave: {p.get('nave')} | {p.get('pasajero')} ({p.get('cantidad')} pasajeros) | {p.get('origen')} -> {p.get('destino')} | {p.get('hora')} | Total: {clp(p.get('total', 0))}")
        print("\n ENCOMIENDAS ")
        for i, e in enumerate(self.registros["encomiendas"], 1):
            print(f"{i}. Nave: {e.get('nave')} | {e.get('remitente')} ({e.get('peso_kg')} kg) | {e.get('origen')} -> {e.get('destino')} | {e.get('hora')} | Total: {clp(e.get('total', 0))}")



CODIGOS_DESTINO = {
    "20A": "Cochamó",
    "20B": "Puelo Bajo",
    "20C": "Contao",
    "25A": "Rio Negro",
    "25B": "Pupelde",
    "30A": "Chepu",
    "30B": "Ayacara",
    "40A": "Pillán",
    "40B": "Reñihue",
    "40C": "Isla Quenac",
    "40D": "Palqui",
    "50A": "Chaitén",
    "50B": "Santa Bárbara",
}

# Día de la semana: 1 = Lunes ..... 7= domingo
ITINERARIO_SEMANAL = {
    1: [  # Lunes
        {"hora": 9, "codigo": "20A", "nave": "CESSNA 310"},
        {"hora": 13, "codigo": "40A", "nave": "CESSNA 208 CARAVAN"},
        {"hora": 17, "codigo": "30A", "nave": "LET 410 UVP-E20"},
    ],
    2: [  # Martes
        {"hora": 9, "codigo": "25A", "nave": "CESSNA 310"},
        {"hora": 13, "codigo": "50A", "nave": "CESSNA 208 CARAVAN"},
        {"hora": 17, "codigo": "40C", "nave": "LET 410 UVP-E20"},
    ],
    3: [  # Miercoles
        {"hora": 9, "codigo": "20B", "nave": "CESSNA 310"},
        {"hora": 13, "codigo": "40B", "nave": "CESSNA 208 CARAVAN"},
        {"hora": 17, "codigo": "30B", "nave": "LET 410 UVP-E20"},
    ],
    4: [  # Jueves
        {"hora": 9, "codigo": "25B", "nave": "CESSNA 310"},
        {"hora": 13, "codigo": "30A", "nave": "CESSNA 208 CARAVAN"},
        {"hora": 17, "codigo": "40D", "nave": "LET 410 UVP-E20"},
    ],
    5: [  # Viernes
        {"hora": 9, "codigo": "20C", "nave": "CESSNA 310"},
        {"hora": 13, "codigo": "50A", "nave": "CESSNA 208 CARAVAN"},
        {"hora": 17, "codigo": "40A", "nave": "LET 410 UVP-E20"},
    ],
    6: [  # Sábado
        {"hora": 9, "codigo": "30B", "nave": "CESSNA 310"},
        {"hora": 13, "codigo": "50B", "nave": "CESSNA 208 CARAVAN"},
        {"hora": 17, "codigo": "25B", "nave": "LET 410 UVP-E20"},
    ],
    7: [  # Domingo
        {"hora": 9, "codigo": "20A", "nave": "CESSNA 310"},
        {"hora": 13, "codigo": "30B", "nave": "CESSNA 208 CARAVAN"},
        {"hora": 17, "codigo": "50B", "nave": "LET 410 UVP-E20"},
    ],
}

def vuelos_fijos_dia(dia_semana: int):
    vuelos = []
    for item in ITINERARIO_SEMANAL.get(dia_semana, []):
        destino = CODIGOS_DESTINO[item["codigo"]]
        vuelos.append({
            "hora": item["hora"],
            "codigo": item["codigo"],
            "nave": item["nave"],
            "origen": ORIGEN,
            "destino": destino,
            "solo_ida": True,
        })
    return vuelos