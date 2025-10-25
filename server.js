
const express = require('express');
const axios = require('axios');
const app = express();
const port = 3000;

app.set('view engine', 'ejs');

app.get('/', async (req, res) => {
    try {
        const response = await axios.get('http://127.0.0.1:5000/api/thorchain-data');
        const data = response.data;
        res.render('index', { data });
    } catch (error) {
        console.error(error);
        res.render('error', { error });
    }
});

app.listen(port, () => {
    console.log(`Frontend server listening at http://localhost:${port}`);
});
