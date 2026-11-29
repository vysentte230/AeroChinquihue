from listadoble import ListaDoble
from objetos import avion
from gestionOperaciones import GestorPasajesEncomiendas
from datetime import date, timedelta


class vuelo:
    def __init__(self, codigo, fecha, hora, destino, avionasignado, estado="programado"):
        self.__codigo = codigo
        self.__fecha = fecha
        self.__hora = hora
        self.__destino = destino
        self.__avion = avionasignado
        self.__estado = estado
        self.__pesousado = 0  # kg de encomiendas ya asignadas a este vuelo

    def getcodigo(self):
        return self.__codigo
    def getfecha(self):
        return self.__fecha
    def gethora(self):
        return self.__hora
    def getdestino(self):
        return self.__destino
    def getavion(self):
        return self.__avion
    def getestado(self):
        return self.__estado

    def setestado(self, estado):
        self.__estado = estado

    def asientosdisponibles(self):
        return self.__avion.asientosdisponibles()

    def cargadisponible(self):
        return self.__avion.getcapacidadcarga() - self.__pesousado

    def asignarcarga(self, kg):
        # False si la encomienda no cabe en este vuelo
        if kg > self.cargadisponible():
            return False
        self.__pesousado += kg
        return True


class gestorvuelos:
    # Aviones de la flota (modelo, pasajeros, carga en kg)
    FLOTA = [
        ("CESSNA 310", 5, 910),
        ("CESSNA 208 CARAVAN", 9, 1315),
        ("LET 410 UVP-E20", 19, 1800),
    ]

    def __init__(self):
        self.vuelos = ListaDoble()
        self.__contador = 1

    def agregarvuelo(self, fecha, hora, destino, modeloflota, estado="programado"):
        # Cada vuelo recibe su propio avion con sus propios asientos,
        # para que ocupar un asiento no afecte a otros vuelos
        for modelo, capacidad, carga in gestorvuelos.FLOTA:
            if modelo == modeloflota:
                nuevo = vuelo(self.__siguientecodigo(), fecha, hora, destino, avion(modelo, capacidad, carga), estado)
                self.vuelos.agregar(nuevo)
                return nuevo
        return None

    def agregarvueloextraordinario(self, fecha, hora, destino, modeloflota):
        # El gerente crea vuelos por motivos urgentes
        return self.agregarvuelo(fecha, hora, destino, modeloflota, "extraordinario")

    def __siguientecodigo(self):
        codigo = "ACH-{:03d}".format(self.__contador)
        self.__contador += 1
        return codigo

    def buscarpordestinoyfecha(self, destino, fecha):
        resultado = []
        for vueloactual in self.vuelos.recorrer():
            if vueloactual.getdestino() == destino and vueloactual.getfecha() == fecha:
                resultado.append(vueloactual)
        return resultado

    def contar(self):
        return len(self.vuelos.recorrer())

    def poblardatos(self, fechainicio, dias):
        # Vuelos diarios a los 13 destinos de la tabla, con los 3 aviones en rotación
        destinos = list(GestorPasajesEncomiendas().destinos.keys())
        horas = ["09:00", "10:30", "12:00", "15:00", "16:30"]
        for d in range(dias):
            fecha = fechainicio + timedelta(days=d)
            for i, destino in enumerate(destinos):
                modelo = gestorvuelos.FLOTA[i % len(gestorvuelos.FLOTA)][0]
                hora = horas[i % len(horas)]
                self.agregarvuelo(fecha.isoformat(), hora, destino, modelo)


if __name__ == "__main__":
    gestor = gestorvuelos()
    gestor.poblardatos(date.today(), 3)
    print("Vuelos poblados:", gestor.contar())
    encontrados = gestor.buscarpordestinoyfecha("Chaitén", date.today().isoformat())
    for v in encontrados:
        print(v.getcodigo(), v.getdestino(), v.getfecha(), v.gethora(), v.getavion().getmodelo())
