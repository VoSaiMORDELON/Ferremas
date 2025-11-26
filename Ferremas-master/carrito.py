from database import obtener_producto, actualizar_stock, registrar_transaccion
import uuid

class Carrito:
    def __init__(self):
        self.items = {}  # producto_id: cantidad
        self.total = 0

    def agregar_producto(self, producto_id, cantidad=1):
        """
        Agrega un producto al carrito
        """
        producto = obtener_producto(producto_id)
        if not producto:
            print(f"❌ Producto {producto_id} no encontrado")
            return False
            
        if producto['stock'] < cantidad:
            print(f"❌ Stock insuficiente. Disponible: {producto['stock']}")
            return False
            
        if producto_id in self.items:
            self.items[producto_id] += cantidad
        else:
            self.items[producto_id] = cantidad
            
        self.total += producto['precio'] * cantidad
        print(f"✅ {cantidad}x {producto['nombre']} agregado al carrito")
        return True

    def quitar_producto(self, producto_id, cantidad=1):
        """
        Quita un producto del carrito
        """
        if producto_id not in self.items:
            print("❌ Producto no está en el carrito")
            return False
            
        producto = obtener_producto(producto_id)
        if not producto:
            return False
            
        if self.items[producto_id] <= cantidad:
            cantidad_a_quitar = self.items[producto_id]
            del self.items[producto_id]
        else:
            cantidad_a_quitar = cantidad
            self.items[producto_id] -= cantidad
            
        self.total -= producto['precio'] * cantidad_a_quitar
        print(f"✅ {cantidad_a_quitar}x {producto['nombre']} quitado del carrito")
        return True

    def ver_carrito(self):
        """
        Muestra el contenido del carrito
        """
        if not self.items:
            print("🛒 El carrito está vacío")
            return
            
        print("\n🛒 Contenido del carrito:")
        print("-" * 50)
        for producto_id, cantidad in self.items.items():
            producto = obtener_producto(producto_id)
            subtotal = producto['precio'] * cantidad
            print(f"{cantidad}x {producto['nombre']} (${producto['precio']} c/u) = ${subtotal}")
        print("-" * 50)
        print(f"Total: ${self.total}")

    def pagar(self, payment_type_code='VD', card_number=None):
        """
        Procesa el pago del carrito
        """
        if not self.items:
            print("❌ El carrito está vacío")
            return False
            
        # Verificar stock antes de procesar
        for producto_id, cantidad in self.items.items():
            producto = obtener_producto(producto_id)
            if producto['stock'] < cantidad:
                print(f"❌ Stock insuficiente para {producto['nombre']}")
                return False

        # Generar orden de compra única
        buy_order = str(uuid.uuid4())[:16]
        session_id = str(uuid.uuid4())

        # Registrar transacción para cada producto
        transactions = []
        for producto_id, cantidad in self.items.items():
            producto = obtener_producto(producto_id)
            
            # Actualizar stock
            if not actualizar_stock(producto_id, cantidad):
                print(f"❌ Error al actualizar stock de {producto['nombre']}")
                return False
                
            # Registrar transacción
            transaction_id = registrar_transaccion(
                buy_order=buy_order,
                session_id=session_id,
                amount=producto['precio'] * cantidad,
                payment_type_code=payment_type_code,
                producto_id=producto_id,
                card_number=card_number
            )
            
            if transaction_id:
                transactions.append(transaction_id)
            else:
                print("❌ Error al registrar la transacción")
                return False

        print(f"\n✅ Pago procesado correctamente")
        print(f"Orden de compra: {buy_order}")
        print(f"Total pagado: ${self.total}")
        
        # Limpiar carrito
        self.items = {}
        self.total = 0
        
        return True 