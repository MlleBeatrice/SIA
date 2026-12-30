/** @type {import('next').NextConfig} */
const nextConfig = {
  images: {
    domains: [
      'localhost',
      'your-bucket.r2.cloudflarestorage.com',
      'api.imole.app',
    ],
    remotePatterns: [
      {
        protocol: 'https',
        hostname: '*.r2.cloudflarestorage.com',
      },
    ],
  },
  reactStrictMode: true,
};

export default nextConfig;
