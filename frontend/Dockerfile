# Multi-stage Dockerfile for Frontend
FROM node:20-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .
ARG VITE_API_BASE_URL=/api/v1
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL
# Số phút không thao tác thì tự đăng xuất (0 = tắt); nhúng vào bundle lúc build.
ARG VITE_IDLE_TIMEOUT_MINUTES=15
ENV VITE_IDLE_TIMEOUT_MINUTES=$VITE_IDLE_TIMEOUT_MINUTES
# Địa chỉ hộp thư mở từ nút "Email" ở sidebar (mặc định Mailpit; thật: https://mail.google.com...).
ARG VITE_MAIL_URL=http://localhost:8025
ENV VITE_MAIL_URL=$VITE_MAIL_URL
RUN npm run build

# Production stage with Nginx
FROM nginx:alpine

COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
