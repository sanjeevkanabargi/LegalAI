FROM node:18-alpine AS base
WORKDIR /app

# Install pnpm
RUN npm install -g pnpm@9

# Install dependencies
COPY package.json pnpm-lock.yaml* ./
RUN pnpm install --frozen-lockfile

# Copy source code
COPY . .

# Production stage
FROM base AS production
RUN pnpm run build
EXPOSE 3000
CMD ["pnpm", "start"]

# Development stage
FROM base AS development
EXPOSE 3000
CMD ["pnpm", "dev"]