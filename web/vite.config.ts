import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { fileURLToPath, URL } from 'node:url'

// Khi phát triển (npm run dev), mọi lời gọi /api được chuyển sang backend đang chạy trong Docker (http://localhost).
// API_TARGET đổi backend đích, VD backend chạy từ mã nguồn: API_TARGET=http://127.0.0.1:8080 hoặc :8081.
export default defineConfig({
  plugins: [react()],
  resolve: { alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) } },
  server: {
    port: 5173,
    proxy: { '/api': process.env.API_TARGET ?? 'http://localhost' },
    // Thư mục dự án có dấu tiếng Việt: trình theo dõi file mặc định trên Windows đôi khi bỏ sót thay đổi
    watch: { usePolling: true, interval: 300 },
  },
  build: {
    rolldownOptions: {
      output: {
        // Thư viện dùng chung tách thành chunk riêng có tên rõ ràng (trước đây gộp chung, đặt tên theo hangSo.ts):
        // sửa code ứng dụng thì trình duyệt vẫn dùng lại bộ nhớ đệm của các chunk thư viện.
        // Các thành phần antd khác (bảng, chọn ngày...) vẫn tách theo trang để trang đầu tải nhẹ.
        codeSplitting: {
          groups: [
            { name: 'react', test: /node_modules[\\/](react|react-dom|react-router|react-router-dom|scheduler)[\\/]/, priority: 3 },
            { name: 'antd-core', test: /node_modules[\\/](@ant-design[\\/](cssinjs|cssinjs-utils|colors|fast-color)|@rc-component[\\/]util|@emotion)[\\/]/, priority: 2 },
            { name: 'dayjs', test: /node_modules[\\/]dayjs[\\/]/, priority: 1 },
            // Hằng số, nhãn trạng thái của ứng dụng: chunk nhỏ riêng, không kéo theo tên cho chunk thư viện dùng chung
            { name: 'hang-so', test: /src[\\/]lib[\\/]hangSo/ },
          ],
        },
      },
    },
  },
})
