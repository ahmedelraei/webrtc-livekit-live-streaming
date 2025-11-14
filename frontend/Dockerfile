FROM node:22-alpine

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy application code
COPY . .

# Expose Vite dev server port
EXPOSE 3000

# Install dependencies on startup (in case node_modules is overwritten by volume mount)
# Then start development server
CMD ["sh", "-c", "npm install && npm run dev -- --host 0.0.0.0"]

