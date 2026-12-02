from gestionOperaciones import GestorPasajesEncomiendas


class menu:
    def __init__(self, lista): # type: ignore
        self.lista = lista
        self.gestor = GestorPasajesEncomiendas()

    def mostrar_menu(self):
        while True:
            print("\n--- Menú ---")
            if self.gestor.estadoemergencia:
                print(">>> ESTADO DE EMERGENCIA ACTIVO: 100% de descuento en pasajes y encomiendas <<<")
            print("1. Elegir primera nave")
            print("2. Elegir segunda nave")
            print("3. Elegir tercera nave")
            print("4. Salir")
            print("5. Declarar estado de emergencia (100% de descuento)")
            print("6. Levantar estado de emergencia")
            opcion = input("Seleccione una opción: ")

            if opcion in ("1", "2", "3"):
                self.mostrar_nave(int(opcion)) # type: ignore
            elif opcion == "4":
                print("Gracias por ver aerochinquiue. ¡Hasta luego!")
                return
            elif opcion == "5":
                self.declarar_emergencia()
            elif opcion == "6":
                self.levantar_emergencia()
            else:
                print("Opción inválida. Intente nuevamente.")

    def declarar_emergencia(self):
        self.gestor.declararestadoemergencia()
        print("Estado de emergencia DECLARADO: los pasajes y encomiendas se otorgan con 100% de descuento.")

    def levantar_emergencia(self):
        self.gestor.levantarestadoemergencia()
        print("Estado de emergencia LEVANTADO: se cobra con normalidad.")

    def mostrar_nave(self, numero): # type: ignore
        actual = self.lista.cabeza # type: ignore
        posicion = 1
        while actual is not None:
            if posicion == numero:
                nave = actual.dato # type: ignore
                print(f"La nave {numero} es {nave.modelo} y tiene capacidad para {nave.capacidad} personas y una capacidad de peso de {nave.peso_kg} kg para los encargos") # type: ignore
                return
            actual = actual.siguiente # type: ignore
            posicion += 1