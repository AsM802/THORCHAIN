const express = require('express');
const { createProxyMiddleware } = require('http-proxy-middleware');
const app = express();
const port = 3000;

const apiUrl = process.env.API_URL || 'http://127.0.0.1:5000';

app.set('view engine', 'ejs');

app.use('/api', createProxyMiddleware({
    target: apiUrl,
    changeOrigin: true,
    pathRewrite: {
        '^/api' : '/api'
    }
}));

app.get('/', (req, res) => {
    res.render('index');
});

app.listen(port, () => {
    console.log(`Frontend server listening at http://localhost:${port}`);
});