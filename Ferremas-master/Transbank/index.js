const path = require('path');
const express = require('express');
const bodyParser = require('body-parser');
const cors = require('cors');
const { WebpayPlus } = require('transbank-sdk');

const app = express();
app.use(cors());
app.use(bodyParser.urlencoded({ extended: true }));
app.use(bodyParser.json());

// Configura el SDK para entorno de prueba
WebpayPlus.configureForTesting();

const tx = new WebpayPlus.Transaction();

app.post('/pay', async (req, res) => {
  let buyOrder = 'orden-' + Date.now();
  let sessionId = 'sesion-' + Math.random();
  let returnUrl = 'http://localhost:3000/return';
  const amount = Number(req.body.amount); // <- Captura desde el formulario


  // Validación y limpieza de parámetros
  buyOrder = String(buyOrder).trim();
  sessionId = String(sessionId).trim();
  returnUrl = String(returnUrl).trim();

  console.log("🧪 Parámetros:", { buyOrder, sessionId, returnUrl, amount });

  try {
const response = await tx.create(buyOrder, sessionId, amount, returnUrl);
    console.log("Transacción creada:", response);
    res.redirect(`${response.url}?token_ws=${response.token}`);
  } catch (error) {
    console.error("ERROR creando transacción:", error.message || error);
    res.status(500).send("Error al crear transacción");
  }
});

app.route('/return')
  .get((req, res) => {
    res.send('<h2>Pago procesado</h2><p>Confirmación en progreso...</p>');
  })
  .post(async (req, res) => {
    const token = req.body.token_ws;
    if (!token) return res.status(400).send('Falta token_ws');

    try {
      const result = await tx.commit(token);
      res.send(`
        <h2>✅ Pago confirmado</h2>
        <p>Monto: $${result.amount}</p>
        <p>Estado: ${result.status}</p>
      `);
    } catch (err) {
      res.status(500).send('Error al confirmar transacción');
    }
  });


app.listen(3000, () => {
  console.log("Servidor corriendo en http://localhost:3000");
});

// Ruta principal para mostrar el botón de pago
app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'index.html'));
});