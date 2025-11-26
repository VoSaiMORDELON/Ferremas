from flask import Flask, render_template, jsonify, request, url_for, redirect
from database import (crear_base, obtener_todos_productos, 
                     registrar_transaccion, actualizar_estado_transaccion,
                     obtener_transaccion, obtener_todas_transacciones,
                     obtener_transaccion_por_orden, eliminar_transaccion_por_token,
                     obtener_transaccion_por_id, eliminar_transaccion_por_id,
                     actualizar_transaccion_por_id, insertar_producto,
                     obtener_producto_por_id, eliminar_producto_por_id,
                     actualizar_producto_por_id, insertar_contacto,
                     obtener_contactos, eliminar_contacto, actualizar_contacto,
                     DB_PATH)
from transbank.webpay.webpay_plus.transaction import Transaction, WebpayOptions
from transbank.common.integration_type import IntegrationType
import random
import traceback
import json
import requests

app = Flask(__name__)

# Configurar Webpay en ambiente de pruebas
COMMERCE_CODE = "597055555532"
API_KEY = "579B532A7440BB0C9079DED94D31EA1615BACEB56610332264630D42D0A36B1C"

# URL base de Webpay para ambiente de pruebas
WEBPAY_URL = "https://webpay3gint.transbank.cl/webpayserver/initTransaction"

# Configurar para ambiente de integración
webpay_options = WebpayOptions(COMMERCE_CODE, API_KEY, IntegrationType.TEST)
tx = Transaction(webpay_options)

# Rutas para la interfaz web
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/productos')
def productos():
    return render_template('productos.html')

@app.route('/carrito')
def carrito():
    return render_template('carrito.html')

@app.route('/contacto')
def contacto():
    return render_template('contacto.html')

# API endpoints para Transbank
@app.route('/api/transacciones', methods=['GET'])
def obtener_transacciones():
    """
    Obtiene todas las transacciones
    """
    try:
        transacciones = obtener_todas_transacciones()
        return jsonify({
            'status': 'success',
            'data': transacciones
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/transacciones/<token>', methods=['GET'])
def obtener_transaccion_por_token(token):
    """
    Obtiene una transacción específica por su token
    """
    try:
        transaccion = obtener_transaccion(token)
        if transaccion:
            return jsonify({
                'status': 'success',
                'data': transaccion
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Transacción no encontrada'
            }), 404
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/transacciones/orden/<orden_compra>', methods=['GET'])
def obtener_transaccion_orden(orden_compra):
    """
    Obtiene una transacción por su número de orden de compra
    """
    try:
        transaccion = obtener_transaccion_por_orden(orden_compra)
        if transaccion:
            return jsonify({
                'status': 'success',
                'data': transaccion
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Transacción no encontrada'
            }), 404
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/transacciones/<int:id>', methods=['DELETE'])
def eliminar_transaccion(id):
    """
    Elimina una transacción específica por su ID
    """
    try:
        transaccion = obtener_transaccion_por_id(id)
        if not transaccion:
            return jsonify({
                'status': 'error',
                'message': 'Transacción no encontrada'
            }), 404

        if eliminar_transaccion_por_id(id):
            return jsonify({
                'status': 'success',
                'message': 'Transacción eliminada correctamente'
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Error al eliminar la transacción'
            }), 500
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/transacciones/<int:id>', methods=['PUT'])
def actualizar_transaccion(id):
    """
    Actualiza una transacción específica por su ID
    """
    try:
        # Verificar si la transacción existe
        transaccion = obtener_transaccion_por_id(id)
        if not transaccion:
            return jsonify({
                'status': 'error',
                'message': 'Transacción no encontrada'
            }), 404

        # Obtener datos del request
        datos = request.json
        if not datos:
            return jsonify({
                'status': 'error',
                'message': 'No se proporcionaron datos para actualizar'
            }), 400

        # Campos permitidos para actualizar
        campos_actualizables = ['monto', 'estado', 'detalle_productos']
        datos_actualizacion = {}

        for campo in campos_actualizables:
            if campo in datos:
                datos_actualizacion[campo] = datos[campo]

        if not datos_actualizacion:
            return jsonify({
                'status': 'error',
                'message': 'No se proporcionaron campos válidos para actualizar'
            }), 400

        # Actualizar la transacción
        if actualizar_transaccion_por_id(id, datos_actualizacion):
            return jsonify({
                'status': 'success',
                'message': 'Transacción actualizada correctamente'
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Error al actualizar la transacción'
            }), 500

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/productos', methods=['GET'])
def obtener_productos():
    """
    Obtiene todos los productos
    """
    try:
        productos = obtener_todos_productos()
        
        # Convertir los productos a formato JSON
        productos_json = []
        for producto in productos:
            productos_json.append({
                'id': producto[0],
                'nombre': producto[1],
                'marca': producto[2],
                'modelo': producto[3],
                'precio': producto[4],
                'stock': producto[5]
            })
            
        return jsonify({
            'status': 'success',
            'data': productos_json
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/productos/<int:id>', methods=['GET'])
def obtener_producto(id):
    """
    Obtiene un producto específico por su ID
    """
    try:
        producto = obtener_producto_por_id(id)
        if producto:
            return jsonify({
                'status': 'success',
                'data': {
                    'id': producto[0],
                    'nombre': producto[1],
                    'marca': producto[2],
                    'modelo': producto[3],
                    'precio': producto[4],
                    'stock': producto[5]
                }
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Producto no encontrado'
            }), 404
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/productos/<int:id>', methods=['DELETE'])
def eliminar_producto(id):
    """
    Elimina un producto específico por su ID
    """
    try:
        # Verificar si el producto existe
        producto = obtener_producto_por_id(id)
        if not producto:
            return jsonify({
                'status': 'error',
                'message': 'Producto no encontrado'
            }), 404

        # Eliminar el producto
        if eliminar_producto_por_id(id):
            return jsonify({
                'status': 'success',
                'message': 'Producto eliminado correctamente'
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Error al eliminar el producto'
            }), 500

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/productos/<int:id>', methods=['PUT'])
def actualizar_producto(id):
    """
    Actualiza un producto específico por su ID
    """
    try:
        # Verificar si el producto existe
        producto = obtener_producto_por_id(id)
        if not producto:
            return jsonify({
                'status': 'error',
                'message': 'Producto no encontrado'
            }), 404

        # Obtener datos del request
        datos = request.json
        if not datos:
            return jsonify({
                'status': 'error',
                'message': 'No se proporcionaron datos para actualizar'
            }), 400

        # Campos permitidos para actualizar
        campos_actualizables = ['nombre', 'marca', 'modelo', 'precio', 'stock']
        datos_actualizacion = {}

        for campo in campos_actualizables:
            if campo in datos:
                # Validar tipos de datos
                if campo == 'precio':
                    if not isinstance(datos[campo], (int, float)):
                        return jsonify({
                            'status': 'error',
                            'message': 'El precio debe ser un número'
                        }), 400
                    datos_actualizacion[campo] = int(datos[campo])
                elif campo == 'stock':
                    if not isinstance(datos[campo], int):
                        return jsonify({
                            'status': 'error',
                            'message': 'El stock debe ser un número entero'
                        }), 400
                    datos_actualizacion[campo] = datos[campo]
                else:
                    datos_actualizacion[campo] = datos[campo]

        if not datos_actualizacion:
            return jsonify({
                'status': 'error',
                'message': 'No se proporcionaron campos válidos para actualizar'
            }), 400

        # Actualizar el producto
        if actualizar_producto_por_id(id, datos_actualizacion):
            # Obtener el producto actualizado
            producto_actualizado = obtener_producto_por_id(id)
            return jsonify({
                'status': 'success',
                'message': 'Producto actualizado correctamente',
                'data': {
                    'id': producto_actualizado[0],
                    'nombre': producto_actualizado[1],
                    'marca': producto_actualizado[2],
                    'modelo': producto_actualizado[3],
                    'precio': producto_actualizado[4],
                    'stock': producto_actualizado[5]
                }
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Error al actualizar el producto'
            }), 500

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/productos', methods=['POST'])
def crear_producto():
    """
    Crea un nuevo producto
    """
    try:
        datos = request.json
        if not datos:
            return jsonify({
                'status': 'error',
                'message': 'No se proporcionaron datos del producto'
            }), 400

        # Validar campos requeridos
        campos_requeridos = ['nombre', 'marca', 'modelo', 'precio', 'stock']
        for campo in campos_requeridos:
            if campo not in datos:
                return jsonify({
                    'status': 'error',
                    'message': f'El campo {campo} es requerido'
                }), 400

        # Validar tipos de datos
        if not isinstance(datos['precio'], (int, float)):
            return jsonify({
                'status': 'error',
                'message': 'El precio debe ser un número'
            }), 400

        if not isinstance(datos['stock'], int):
            return jsonify({
                'status': 'error',
                'message': 'El stock debe ser un número entero'
            }), 400

        # Insertar el producto
        producto_id = insertar_producto(
            nombre=datos['nombre'],
            marca=datos['marca'],
            modelo=datos['modelo'],
            precio=int(datos['precio']),
            stock=datos['stock']
        )

        if producto_id:
            return jsonify({
                'status': 'success',
                'message': 'Producto creado correctamente',
                'data': {
                    'id': producto_id,
                    **datos
                }
            }), 201
        else:
            return jsonify({
                'status': 'error',
                'message': 'Error al crear el producto'
            }), 500

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/contacto', methods=['POST'])
def guardar_contacto():
    """
    Guarda un nuevo contacto en la base de datos
    """
    try:
        print("Recibiendo solicitud de contacto...")
        datos = request.json
        if not datos:
            print("Error: No se recibieron datos")
            return jsonify({
                'status': 'error',
                'message': 'No se proporcionaron datos'
            }), 400

        # Validar campos requeridos
        campos_requeridos = ['nombre', 'apellido', 'telefono', 'correo', 'mensaje']
        for campo in campos_requeridos:
            if campo not in datos:
                print(f"Error: Campo faltante: {campo}")
                return jsonify({
                    'status': 'error',
                    'message': f'El campo {campo} es requerido'
                }), 400
            if not datos[campo] or not str(datos[campo]).strip():
                print(f"Error: Campo vacío: {campo}")
                return jsonify({
                    'status': 'error',
                    'message': f'El campo {campo} no puede estar vacío'
                }), 400

        print("Datos recibidos:", datos)
        
        # Guardar en la base de datos
        resultado = insertar_contacto(
            nombre=datos['nombre'],
            apellido=datos['apellido'],
            telefono=datos['telefono'],
            correo=datos['correo'],
            mensaje=datos['mensaje']
        )

        if resultado:
            print("Contacto guardado exitosamente")
            return jsonify({
                'status': 'success',
                'message': 'Contacto guardado correctamente'
            })
        else:
            print("Error al guardar en la base de datos")
            return jsonify({
                'status': 'error',
                'message': 'Error al guardar el contacto en la base de datos'
            }), 500

    except Exception as e:
        print(f"Error inesperado: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'Error al procesar la solicitud: {str(e)}'
        }), 500

@app.route('/api/contacto', methods=['GET'])
def obtener_todos_contactos():
    """
    Obtiene todos los contactos almacenados en la base de datos
    """
    try:
        print("Obteniendo todos los contactos...")
        contactos = obtener_contactos()
        
        return jsonify({
            'status': 'success',
            'data': contactos,
            'total': len(contactos)
        })
    except Exception as e:
        print(f"Error al obtener contactos: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'Error al obtener los contactos: {str(e)}'
        }), 500

@app.route('/api/contacto/<int:id>', methods=['DELETE'])
def eliminar_contacto_por_id(id):
    """
    Elimina un contacto específico por su ID
    """
    try:
        print(f"Intentando eliminar contacto con ID: {id}")
        
        if eliminar_contacto(id):
            return jsonify({
                'status': 'success',
                'message': f'Contacto con ID {id} eliminado correctamente'
            })
        else:
            return jsonify({
                'status': 'error',
                'message': f'No se encontró el contacto con ID {id}'
            }), 404
            
    except Exception as e:
        print(f"Error al eliminar contacto: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'Error al eliminar el contacto: {str(e)}'
        }), 500

@app.route('/api/contacto/<int:id>', methods=['PUT'])
def actualizar_contacto_por_id(id):
    """
    Actualiza un contacto específico por su ID
    """
    try:
        print(f"Intentando actualizar contacto con ID: {id}")
        datos = request.json
        if not datos:
            return jsonify({
                'status': 'error',
                'message': 'No se proporcionaron datos para actualizar'
            }), 400

        # Validar campos permitidos
        campos_permitidos = ['nombre', 'apellido', 'telefono', 'correo', 'mensaje']
        datos_actualizacion = {}
        
        for campo in campos_permitidos:
            if campo in datos:
                if not datos[campo] or not str(datos[campo]).strip():
                    return jsonify({
                        'status': 'error',
                        'message': f'El campo {campo} no puede estar vacío'
                    }), 400
                datos_actualizacion[campo] = datos[campo].strip()

        if not datos_actualizacion:
            return jsonify({
                'status': 'error',
                'message': 'No se proporcionaron campos válidos para actualizar'
            }), 400

        print("Datos a actualizar:", datos_actualizacion)
        
        if actualizar_contacto(id, datos_actualizacion):
            return jsonify({
                'status': 'success',
                'message': f'Contacto con ID {id} actualizado correctamente'
            })
        else:
            return jsonify({
                'status': 'error',
                'message': f'No se encontró el contacto con ID {id}'
            }), 404
            
    except Exception as e:
        print(f"Error al actualizar contacto: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f'Error al actualizar el contacto: {str(e)}'
        }), 500

# Rutas existentes para el proceso de pago
@app.route('/crear-transaccion', methods=['POST'])
def crear_transaccion():
    try:
        # Obtener datos del carrito
        datos = request.json
        monto = int(datos.get('total'))
        productos = datos.get('productos', [])  # Lista de productos en el carrito
        
        if monto <= 0:
            return jsonify({'error': 'El monto debe ser mayor a 0'}), 400
        
        # Crear orden de compra única
        orden_compra = f"ORDEN{random.randint(1000000, 9999999)}"
        session_id = f"SESION{random.randint(1000000, 9999999)}"
        
        # URL de retorno después del pago
        return_url = url_for('confirmar_transaccion', _external=True, _scheme='http')
        
        print(f"Iniciando transacción:")
        print(f"- Monto: {monto}")
        print(f"- Orden: {orden_compra}")
        print(f"- Session ID: {session_id}")
        print(f"- Return URL: {return_url}")
        
        try:
            response = tx.create(
                buy_order=orden_compra,
                session_id=session_id,
                amount=monto,
                return_url=return_url
            )
            
            print(f"Respuesta de Webpay (raw): {response}")
            print(f"Tipo de respuesta: {type(response)}")
            
            # Extraer token de la respuesta
            if hasattr(response, 'token'):
                token = response.token
            elif isinstance(response, dict):
                token = response.get('token_ws') or response.get('token')
            else:
                try:
                    response_dict = response.__dict__ if hasattr(response, '__dict__') else dict(response)
                    token = response_dict.get('token_ws') or response_dict.get('token')
                except:
                    print("No se pudo obtener el token de la respuesta")
                    raise ValueError("No se pudo obtener el token de la respuesta")

            if not token:
                print("Token faltante en la respuesta")
                raise ValueError("Token faltante en la respuesta")
            
            print(f"Token obtenido: {token}")
            
            # Registrar la transacción en la base de datos
            detalle_productos = json.dumps(productos)  # Convertir lista de productos a JSON
            if not registrar_transaccion(
                orden_compra=orden_compra,
                token=token,
                monto=monto,
                estado='INICIADA',
                detalle_productos=detalle_productos
            ):
                raise ValueError("Error al registrar la transacción en la base de datos")
            
            # Construir URL de redirección
            redirect_url = f"{WEBPAY_URL}?token_ws={token}"
            print(f"URL de redirección: {redirect_url}")
            
            return jsonify({
                'url': redirect_url,
                'token': token
            })
            
        except Exception as e:
            print(f"Error al crear transacción en Webpay:")
            print(f"- Error: {str(e)}")
            print(f"- Traceback: {traceback.format_exc()}")
            raise
            
    except Exception as e:
        error_msg = f"Error al procesar la transacción: {str(e)}"
        print(error_msg)
        print(f"Traceback completo: {traceback.format_exc()}")
        return jsonify({'error': error_msg}), 500

@app.route('/confirmar-transaccion', methods=['GET', 'POST'])
def confirmar_transaccion():
    try:
        token = request.args.get('token_ws')
        
        if not token:
            print("No se recibió token de Webpay")
            actualizar_estado_transaccion(token, 'ERROR', 'TOKEN_NO_RECIBIDO')
            return render_template('error.html')
        
        print(f"Confirmando transacción con token: {token}")
        
        response = tx.commit(token=token)
        print(f"Respuesta de confirmación: {response}")
        
        if isinstance(response, dict):
            status = response.get('status')
            response_code = response.get('response_code')
            amount = response.get('amount')
            buy_order = response.get('buy_order')
        else:
            status = response.status
            response_code = getattr(response, 'response_code', None)
            amount = response.amount
            buy_order = response.buy_order
        
        # Verificar si la transacción fue exitosa
        is_approved = (status == 'AUTHORIZED' or response_code == 0)
        
        # Actualizar estado en la base de datos
        nuevo_estado = 'COMPLETADA' if is_approved else 'RECHAZADA'
        actualizar_estado_transaccion(
            token=token,
            estado=nuevo_estado,
            response_code=str(response_code) if response_code is not None else None
        )
        
        if is_approved:
            return render_template('exito.html',
                                monto=amount,
                                orden_compra=buy_order)
        else:
            return render_template('error.html')
            
    except Exception as e:
        print(f"Error al confirmar transacción: {str(e)}")
        print(f"Traceback completo: {traceback.format_exc()}")
        if token:
            actualizar_estado_transaccion(token, 'ERROR', str(e)[:100])
        return render_template('error.html')

@app.route('/api/convertir/clp-a-usd', methods=['GET'])
def convertir_clp_a_usd():
    """
    Convierte un monto de CLP a USD usando la API de mindicador.cl
    Ejemplo: /api/convertir/clp-a-usd?monto=10000
    """
    try:
        monto_clp = float(request.args.get("monto", 0))
        if monto_clp <= 0:
            return jsonify({
                "error": "El monto debe ser mayor a 0"
            }), 400

        print(f"Convirtiendo {monto_clp} CLP a USD")
        
        # Obtener el valor del dólar desde miindicador.cl
        response = requests.get("https://mindicador.cl/api/dolar")
        if response.status_code != 200:
            return jsonify({
                "error": "Error al obtener el valor del dólar"
            }), 500
            
        data = response.json()
        valor_dolar = data["serie"][0]["valor"]
        
        monto_usd = round(monto_clp / valor_dolar, 2)
        
        print(f"Tasa de cambio: {valor_dolar} CLP/USD")
        print(f"Resultado: {monto_usd} USD")

        return jsonify({
            "monto_clp": monto_clp,
            "tasa_dolar": valor_dolar,
            "monto_usd": monto_usd
        })

    except ValueError as e:
        return jsonify({
            "error": "El monto debe ser un número válido"
        }), 400
    except Exception as e:
        print(f"Error en la conversión: {str(e)}")
        return jsonify({
            "error": f"Error al procesar la conversión: {str(e)}"
        }), 500

if __name__ == '__main__':
    print(f"📁 Usando base de datos en: {DB_PATH}")
    crear_base()
    app.run(debug=True, host='127.0.0.1', port=5000) 