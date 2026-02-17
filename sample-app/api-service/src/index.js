const express = require('express');
const helmet = require('helmet');
const bodyParser = require('body-parser');
const healthRoutes = require('./routes/health');
const userRoutes = require('./routes/users');

const app = express();
const PORT = process.env.PORT || 3000;

app.use(helmet());
app.use(bodyParser.json());

app.use('/health', healthRoutes);
app.use('/api/users', userRoutes);

app.listen(PORT, () => {
  console.log(`API service running on port ${PORT}`);
});

module.exports = app;
