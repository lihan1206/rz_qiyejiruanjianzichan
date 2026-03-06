# Build stage
FROM docker.m.daocloud.io/library/node:20-slim AS builder
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm config set registry https://registry.npmmirror.com && \
    npm ci
COPY . .
ENV NEXT_PUBLIC_API_URL=""
RUN npm run build

# Production stage
FROM docker.m.daocloud.io/library/nginx:alpine
COPY --from=builder /app/out /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
