# Bước 1: build giao diện React bằng Vite
FROM node:22-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

# Bước 2: Apache HTTP Server phục vụ file tĩnh và chuyển /api sang backend
FROM httpd:2.4-alpine
# Bật các module cần dùng (proxy, rewrite, headers) và nạp cấu hình riêng của phòng khám
RUN sed -i \
      -e 's/^#\(LoadModule proxy_module \)/\1/' \
      -e 's/^#\(LoadModule proxy_http_module \)/\1/' \
      -e 's/^#\(LoadModule rewrite_module \)/\1/' \
      -e 's/^#\(LoadModule headers_module \)/\1/' \
      conf/httpd.conf \
 && echo 'Include conf/extra/phongkham.conf' >> conf/httpd.conf \
 && rm -rf htdocs/*
COPY apache/phongkham.conf conf/extra/phongkham.conf
COPY --from=build /app/dist /usr/local/apache2/htdocs/
EXPOSE 80
