const request = require('supertest');
const app = require('../src/index');

describe('Health API', () => {
  test('GET /health returns healthy status', async () => {
    const res = await request(app).get('/health');
    expect(res.statusCode).toBe(200);
    expect(res.body.status).toBe('healthy');
  });

  test('GET /health/ready returns ready', async () => {
    const res = await request(app).get('/health/ready');
    expect(res.statusCode).toBe(200);
    expect(res.body.ready).toBe(true);
  });
});

describe('Users API', () => {
  test('GET /api/users without token returns 401', async () => {
    const res = await request(app).get('/api/users');
    expect(res.statusCode).toBe(401);
  });

  test('POST /api/users/login with valid email returns token', async () => {
    const res = await request(app)
      .post('/api/users/login')
      .send({ email: 'alice@example.com' });
    expect(res.statusCode).toBe(200);
    expect(res.body).toHaveProperty('token');
  });

  test('POST /api/users/login with invalid email returns 401', async () => {
    const res = await request(app)
      .post('/api/users/login')
      .send({ email: 'invalid@example.com' });
    expect(res.statusCode).toBe(401);
  });
});
