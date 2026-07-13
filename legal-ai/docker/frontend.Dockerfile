FROM node:18-alpine AS base
WORKDIR /app

# Install pnpm and curl for health check
RUN npm install -g pnpm@9.0.0 && apk add --no-cache curl

# Copy package files and workspace config
COPY frontend/package.json ./package.json
COPY pnpm-lock.yaml ./
COPY pnpm-workspace.yaml ./

# Install dependencies using pnpm (from monorepo root)
RUN pnpm install --no-frozen-lockfile

# Copy rest of source
COPY frontend/ ./

# Production stage
FROM base AS production
RUN pnpm run build
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD curl -f http://localhost:3000/dashboard || exit 1
CMD ["pnpm", "start"]

# Development stage
FROM base AS development
EXPOSE 3000
ENV HOST=0.0.0.0
ENV NODE_ENV=development
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD curl -f http://localhost:3000 || exit 1
CMD ["pnpm", "run", "dev"]