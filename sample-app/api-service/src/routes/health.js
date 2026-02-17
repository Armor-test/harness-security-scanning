const express = require('express');
const router = express.Router();

router.get('/', (req, res) => {
  res.json({ status: 'healthy', timestamp: new Date().toISOString() });
});

router.get('/ready', (req, res) => {
  res.json({ ready: true });
});

module.exports = router;
