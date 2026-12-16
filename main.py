import sys
from PySide6.QtWidgets import QApplication
from listadoble import ListaDoble
from interfaz import VentanaAeroChinquihue
from inicio import VentanaInicio
from gerente import GestorOperaciones
from pathlib import Path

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
        ruta_gerente = Path(__file__).resolve().parent / "gerente.ui"
        ventana3 = GestorOperaciones(str(ruta_gerente))
        ventana2 = VentanaAeroChinquihue(self.lista)
        ventana1 = VentanaInicio(ventana_reservas=ventana2)
        ventana1.asignar_ventana_gerente(ventana3)
        ventana1.show()
        sys.exit(app.exec())


if __name__ == "__main__":
    aplicacion = main()
    aplicacion.iniciar()