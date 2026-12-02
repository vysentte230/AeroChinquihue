from NodoDoble import NodoDoble


class ListaDoble:
    def __init__(self):
        self.cabeza = None
        self.cola = None

    def agregar(self, dato): # type: ignore
        nuevo = NodoDoble(dato) # type: ignore
        if self.cabeza is None:
            self.cabeza = self.cola = nuevo
        else:
            nuevo.anterior = self.cola # type: ignore
            self.cola.siguiente = nuevo # type: ignore
            self.cola = nuevo