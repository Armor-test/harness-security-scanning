# Intentionally using node:16-alpine (EOL) for container security scan findings
FROM node:16-alpine

WORKDIR /app

COPY package*.json ./
RUN npm ci --only=production

COPY src/ ./src/

EXPOSE 3000

USER node
CMD ["node", "src/index.js"]
