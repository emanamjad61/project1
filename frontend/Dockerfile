FROM node:20-alpine AS builder
WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .
RUN npm run build

FROM node:20-alpine
WORKDIR /srv/app

RUN npm install -g serve

COPY --from=builder /app/dist .

EXPOSE 5173
CMD ["serve", "-s", ".", "-l", "tcp://0.0.0.0:5173"]
