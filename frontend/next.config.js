/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  swcMinify: true,
  trailingSlash: false,
  poweredByHeader: false,
  experimental: {
    optimizePackageImports: ['framer-motion', '@tanstack/react-query']
  }
}

module.exports = nextConfig