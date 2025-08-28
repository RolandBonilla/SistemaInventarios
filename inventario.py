import sqlite3

# La clase Producto representa cada artículo que tenemos en la ferretería.
# Cada producto tiene un ID único, un nombre, una cantidad en stock y un precio.
class Producto:
    def __init__(self, id_producto, nombre, cantidad, precio):
        self.id_producto = id_producto  # Identificador único del producto
        self.nombre = nombre
        self.cantidad = cantidad
        self.precio = precio

    # Métodos para obtener la información del producto
    def obtener_id(self):
        return self.id_producto

    def obtener_nombre(self):
        return self.nombre

    def obtener_cantidad(self):
        return self.cantidad

    def obtener_precio(self):
        return self.precio

    # Métodos para actualizar cantidad y precio cuando sea necesario
    def actualizar_cantidad(self, nueva_cantidad):
        self.cantidad = nueva_cantidad

    def actualizar_precio(self, nuevo_precio):
        self.precio = nuevo_precio


# Esta clase Inventario es la que usa un diccionario para administrar todos los productos.
# Eso nos facilita encontrar productos rápidamente usando su ID como clave.
class Inventario:
    def __init__(self):
        self.productos = {}

    # Agrega un producto al inventario. Antes verifico que no exista uno con el mismo ID.
    def añadir_producto(self, producto):
        if producto.obtener_id() in self.productos:
            print("Ups, ese ID ya está en uso. No se pudo añadir el producto.")
            return
        self.productos[producto.obtener_id()] = producto
        insertar_producto_db(producto)
        print(f"Producto '{producto.obtener_nombre()}' agregado correctamente.")

    # Elimina un producto por su ID, si existe.
    def eliminar_producto(self, id_producto):
        if id_producto in self.productos:
            del self.productos[id_producto]
            eliminar_producto_db(id_producto)
            print(f"Producto con ID '{id_producto}' eliminado exitosamente.")
        else:
            print("No encontré ese producto para eliminarlo.")

    # Actualiza la cantidad y/o el precio de un producto específico.
    def actualizar_producto(self, id_producto, cantidad=None, precio=None):
        if id_producto in self.productos:
            if cantidad is not None:
                self.productos[id_producto].actualizar_cantidad(cantidad)
            if precio is not None:
                self.productos[id_producto].actualizar_precio(precio)
            actualizar_producto_db(id_producto, cantidad, precio)
            print(f"Producto con ID '{id_producto}' actualizado.")
        else:
            print("No encontré ese producto para actualizarlo.")

    # Busca productos cuyo nombre contenga la palabra o frase que ingreses.
    def buscar_producto(self, nombre):
        resultados = [p for p in self.productos.values() if nombre.lower() in p.obtener_nombre().lower()]
        return resultados

    # Muestra todos los productos en el inventario con sus detalles.
    def mostrar_productos(self):
        if not self.productos:
            print("El inventario está vacío, aún no hemos añadido productos.")
            return
        print("\n--- Inventario Ferretería ---")
        for p in self.productos.values():
            print(f"ID: {p.obtener_id()} | Nombre: {p.obtener_nombre()} | Cantidad: {p.obtener_cantidad()} | Precio: ${p.obtener_precio():.2f}")
        print()


# Las siguientes funciones gestionan la conexión con la base SQLite para guardar todo.
def crear_tabla():
    conexion = sqlite3.connect('ferreteria_inventario.db')
    cursor = conexion.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS productos (
            id_producto TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            cantidad INTEGER NOT NULL,
            precio REAL NOT NULL
        )
    ''')
    conexion.commit()
    conexion.close()

def insertar_producto_db(producto):
    conexion = sqlite3.connect('ferreteria_inventario.db')
    cursor = conexion.cursor()
    try:
        cursor.execute('''
            INSERT INTO productos (id_producto, nombre, cantidad, precio) VALUES (?, ?, ?, ?)
        ''', (producto.obtener_id(), producto.obtener_nombre(), producto.obtener_cantidad(), producto.obtener_precio()))
        conexion.commit()
    except sqlite3.IntegrityError:
        print("El ID ingresado ya existe en la base de datos. Intenta con otro.")
    finally:
        conexion.close()

def eliminar_producto_db(id_producto):
    conexion = sqlite3.connect('ferreteria_inventario.db')
    cursor = conexion.cursor()
    cursor.execute('DELETE FROM productos WHERE id_producto = ?', (id_producto,))
    conexion.commit()
    conexion.close()

def actualizar_producto_db(id_producto, cantidad=None, precio=None):
    conexion = sqlite3.connect('ferreteria_inventario.db')
    cursor = conexion.cursor()
    if cantidad is not None and precio is not None:
        cursor.execute('UPDATE productos SET cantidad = ?, precio = ? WHERE id_producto = ?', (cantidad, precio, id_producto))
    elif cantidad is not None:
        cursor.execute('UPDATE productos SET cantidad = ? WHERE id_producto = ?', (cantidad, id_producto))
    elif precio is not None:
        cursor.execute('UPDATE productos SET precio = ? WHERE id_producto = ?', (precio, id_producto))
    conexion.commit()
    conexion.close()

# Carga desde la base de datos todos los productos guardados al iniciar el programa.
def cargar_productos(inventario):
    conexion = sqlite3.connect('ferreteria_inventario.db')
    cursor = conexion.cursor()
    cursor.execute('SELECT * FROM productos')
    filas = cursor.fetchall()
    for fila in filas:
        id_producto, nombre, cantidad, precio = fila
        producto = Producto(id_producto, nombre, cantidad, precio)
        inventario.productos[id_producto] = producto
    conexion.close()


# Aquí está el menú que el usuario verá para manejar el inventario con opciones sencillas.
def menu():
    crear_tabla()
    inventario = Inventario()
    cargar_productos(inventario)

    while True:
        print("\n===== MENÚ DE LA FERRETERÍA =====")
        print("1. Añadir producto nuevo")
        print("2. Eliminar producto existente")
        print("3. Actualizar un producto")
        print("4. Buscar producto por nombre")
        print("5. Mostrar todo el inventario")
        print("6. Salir")

        opcion = input("Selecciona una opción: ")

        if opcion == '1':
            idp = input("Ingresa ID único para el producto (ej: FER001): ")
            nombre = input("Nombre del producto (ej: Martillo): ")
            try:
                cantidad = int(input("Cantidad disponible: "))
                precio = float(input("Precio por unidad: "))
                prod = Producto(idp, nombre, cantidad, precio)
                inventario.añadir_producto(prod)
            except ValueError:
                print("Por favor, ingresa un número válido para cantidad y precio.")

        elif opcion == '2':
            idp = input("ID del producto que quieres eliminar: ")
            inventario.eliminar_producto(idp)

        elif opcion == '3':
            idp = input("ID del producto que deseas actualizar: ")
            cant = input("Nueva cantidad (deja vacío para no modificar): ")
            prec = input("Nuevo precio (deja vacío para no modificar): ")
            cantidad = int(cant) if cant.isdigit() else None
            precio = float(prec) if prec.replace('.', '', 1).isdigit() else None
            inventario.actualizar_producto(idp, cantidad, precio)

        elif opcion == '4':
            nombre = input("Escribe el nombre o parte del nombre del producto a buscar: ")
            resultados = inventario.buscar_producto(nombre)
            if resultados:
                print("Productos encontrados:")
                for p in resultados:
                    print(f"ID: {p.obtener_id()} | Nombre: {p.obtener_nombre()} | Cantidad: {p.obtener_cantidad()} | Precio: ${p.obtener_precio():.2f}")
            else:
                print("No encontramos ningún producto con ese nombre.")

        elif opcion == '5':
            inventario.mostrar_productos()

        elif opcion == '6':
            print("Gracias por usar nuestro sistema de inventarios. ¡Hasta luego!")
            break

        else:
            print("Opción inválida, intenta de nuevo.")

# Aquí es donde arranca todo, ejecutando el menú.
if __name__ == '__main__':
    menu()
