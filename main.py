import sys
from PySide6.QtWidgets import QApplication
from listadoble import ListaDoble
from interfaz import VentanaAeroChinquihue


class Nave:
    def __init__(self, modelo, capacidad, peso_kg): # type: ignore
        self.modelo = modelo
        self.capacidad = capacidad
        self.peso_kg = peso_kg


class main:
    def __init__(self):
        self.lista = ListaDoble()
        self.lista.agregar(Nave("CESSNA 310", 5, 910)) # type: ignore
        self.lista.agregar(Nave("CESSNA 208 CARAVAN", 9, 1315)) # type: ignore
        self.lista.agregar(Nave("LET 410 UVP-E20", 19, 1800)) # type: ignore

    def iniciar(self):
        app = QApplication(sys.argv)
        ventana = VentanaAeroChinquihue(self.lista)
        ventana.show()
        sys.exit(app.exec())


if __name__ == "__main__":
    aplicacion = main()
    aplicacion.iniciar()