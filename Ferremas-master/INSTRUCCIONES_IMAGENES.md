# 📸 Instrucciones para Agregar Imágenes

## 📁 Ubicación de las Imágenes

Las imágenes deben colocarse en la carpeta:
```
Ferremas-master/static/imagenes/
```

## 📝 Nombres de Archivos Requeridos

Para que las imágenes se muestren correctamente, usa estos nombres exactos:

### Herramientas Manuales:
1. `martillo-stanley.jpg` - Martillo de Acero Profesional
2. `destornilladores-bahco.jpg` - Juego de Destornilladores
3. `alicates-knipex.jpg` - Alicates Universales
4. `llave-ajustable-crescent.jpg` - Llave Inglesa Ajustable

### Herramientas Eléctricas:
5. `taladro-dewalt.jpg` - Taladro Percutor
6. `sierra-circular-bosch.jpg` - Sierra Circular
7. `pulidora-makita.jpg` - Pulidora Angular
8. `atornillador-blackdecker.jpg` - Atornillador Eléctrico

### Materiales:
9. `tornillos-caja.jpg` - Tornillos Autorroscantes
10. `pintura-latex.jpg` - Pintura Látex
11. `cable-electrico.jpg` - Cable Eléctrico

### Seguridad:
12. `casco-seguridad.jpg` - Casco de Seguridad
13. `guantes-cuero.jpg` - Guantes de Seguridad
14. `gafas-seguridad.jpg` - Gafas de Seguridad

## 🖼️ Especificaciones Recomendadas

- **Formato**: JPG, PNG o WebP
- **Tamaño**: 400x400 píxeles (o proporción cuadrada similar)
- **Peso**: Menos de 200KB por imagen (para carga rápida)
- **Calidad**: Buena resolución pero optimizada para web

## 🔧 Cómo Cambiar una Imagen Específica

Si quieres cambiar la imagen de un producto específico:

1. Abre el archivo: `templates/carrito.html`
2. Busca el producto por su `id` (líneas ~455-600)
3. Cambia la propiedad `imagen` con la nueva ruta:

```javascript
{
    id: 1,
    nombre: 'Martillo de Acero Profesional',
    // ... otros campos ...
    imagen: '/static/imagenes/tu-nueva-imagen.jpg'  // ← Cambia aquí
}
```

## 🌐 Usar Imágenes de Internet

Si prefieres usar imágenes de internet en lugar de locales, puedes usar URLs completas:

```javascript
imagen: 'https://ejemplo.com/imagen.jpg'
```

## ✅ Verificar que Funciona

1. Coloca las imágenes en `static/imagenes/`
2. Reinicia el servidor Flask
3. Recarga la página del carrito
4. Las imágenes deberían aparecer automáticamente

Si una imagen no se encuentra, se mostrará un placeholder con el texto "📦 Sin imagen".

