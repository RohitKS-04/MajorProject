# =============================================================================
# Frontend Dockerfile — Multi-stage build
#
# Stage 1 (builder): Install deps + build the React/Vite production bundle
# Stage 2 (runner):  Serve the static bundle with nginx
# =============================================================================

# ── Stage 1: Build ──────────────────────────────────────────────────────────
FROM node:20-slim AS builder

WORKDIR /build

# Install dependencies first (layer-cached)
COPY package.json package-lock.json* ./
RUN npm ci

# Copy source
COPY . .

# Build the production bundle
# VITE_API_BASE_URL is NOT baked here — the nginx proxy handles /api rewrites
RUN npm run build

# ── Stage 2: Serve ──────────────────────────────────────────────────────────
FROM nginx:1.25-alpine AS runner

# Remove nginx default config
RUN rm /etc/nginx/conf.d/default.conf

# Copy our nginx config
COPY nginx.conf /etc/nginx/conf.d/app.conf

# Copy the built assets from Stage 1
COPY --from=builder /build/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
