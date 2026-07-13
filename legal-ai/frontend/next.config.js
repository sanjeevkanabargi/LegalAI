/** @type {import('next').NextConfig} */
const nextConfig = {
  // Enable React Strict Mode for better development experience
  reactStrictMode: true,
  
  // Enable SWC compiler for better performance
  swcMinify: true,
  
  // Output standalone for Docker production builds
  output: 'standalone',
  
  // Image optimization settings
  images: {
    unoptimized: true,
  },
  
  // Environment variables
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  },
  
  // Rewrites to proxy API requests to the API Gateway
  async rewrites() {
    return [
      {
        source: '/api/chat',
        destination: `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/ai/chat/stream`,
      },
      {
        source: '/api/search',
        destination: `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/search/search`,
      },
    ];
  },
  
  // Webpack configuration for path aliases
  webpack: (config, { isServer }) => {
    if (!isServer) {
      config.resolve.symlinks = false;
    }
    config.resolve.alias = {
      ...config.resolve.alias,
      '@': __dirname,
      '@/components': __dirname + '/components',
      '@/lib': __dirname + '/lib',
      '@/app': __dirname + '/app',
    };
    return config;
  },
};

module.exports = nextConfig;