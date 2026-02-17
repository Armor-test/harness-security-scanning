const express = require('express');
const router = express.Router();
const _ = require('lodash');
const jwt = require('jsonwebtoken');
const { authenticateToken } = require('../middleware/auth');

const JWT_SECRET = process.env.JWT_SECRET || 'demo-secret-key';

const users = [
  { id: 1, name: 'Alice', email: 'alice@example.com', role: 'admin' },
  { id: 2, name: 'Bob', email: 'bob@example.com', role: 'user' },
  { id: 3, name: 'Charlie', email: 'charlie@example.com', role: 'user' },
];

router.get('/', authenticateToken, (req, res) => {
  const filtered = _.map(users, (u) => _.pick(u, ['id', 'name', 'email']));
  res.json(filtered);
});

router.get('/:id', authenticateToken, (req, res) => {
  const user = _.find(users, { id: parseInt(req.params.id, 10) });
  if (!user) return res.status(404).json({ error: 'User not found' });
  res.json(_.omit(user, ['role']));
});

router.post('/login', (req, res) => {
  const { email } = req.body;
  const user = _.find(users, { email });
  if (!user) return res.status(401).json({ error: 'Invalid credentials' });

  const token = jwt.sign({ id: user.id, role: user.role }, JWT_SECRET, {
    expiresIn: '1h',
  });
  res.json({ token });
});

module.exports = router;
