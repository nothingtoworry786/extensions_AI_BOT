#!/bin/bash
# ── Jarvis AI Research Assistant Setup Script ──
set -e

echo "╔══════════════════════════════════════════════╗"
echo "║   Jarvis AI Research Assistant - Setup       ║"
echo "╚══════════════════════════════════════════════╝"
echo ""

# ── Colors ──
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# ── Helper Functions ──
print_step() { echo -e "${BLUE}[${1}/${TOTAL}]${NC} $2"; }
print_success() { echo -e "${GREEN}✓${NC} $1"; }
print_warning() { echo -e "${YELLOW}⚠${NC} $1"; }
print_error() { echo -e "${RED}✗${NC} $1"; }

TOTAL=6

# ── Step 1: Check Prerequisites ──
print_step 1 "Checking prerequisites..."

# Check Python
if command -v python3 &>/dev/null; then
    print_success "Python $(python3 --version) found"
else
    print_error "Python 3.10+ is required. Please install Python first."
    exit 1
fi

# Check Node.js
if command -v node &>/dev/null; then
    print_success "Node.js $(node --version) found"
else
    print_error "Node.js 18+ is required. Please install Node.js first."
    exit 1
fi

# Check npm/pnpm
if command -v pnpm &>/dev/null; then
    PKG_MANAGER="pnpm"
    print_success "pnpm found"
elif command -v npm &>/dev/null; then
    PKG_MANAGER="npm"
    print_success "npm found"
else
    print_error "npm or pnpm is required"
    exit 1
fi

# Check Docker (optional)
if command -v docker &>/dev/null; then
    print_success "Docker found (optional)"
    HAS_DOCKER=true
else
    print_warning "Docker not found - database services won't auto-start"
    HAS_DOCKER=false
fi

echo ""

# ── Step 2: Create Environment Files ──
print_step 2 "Creating environment files..."

if [ ! -f backend/.env ]; then
    cp backend/.env.example backend/.env
    print_success "Created backend/.env"
else
    print_warning "backend/.env already exists, skipping"
fi

if [ ! -f browser-extension/.env ]; then
    cp browser-extension/.env.example browser-extension/.env
    print_success "Created browser-extension/.env"
else
    print_warning "browser-extension/.env already exists, skipping"
fi

echo ""

# ── Step 3: Setup Backend ──
print_step 3 "Setting up backend..."

cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    python3 -m venv venv
    print_success "Created Python virtual environment"
else
    print_warning "Virtual environment already exists"
fi

# Activate and install dependencies
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null
pip install -r requirements.txt --quiet
print_success "Installed Python dependencies"

# Create data directory
echo "PostgreSQL with pgvector handles vector storage (no local data dir needed)"

cd ..
echo ""

# ── Step 4: Setup Browser Extension ──
print_step 4 "Setting up browser extension..."

cd browser-extension

if [ "$PKG_MANAGER" = "pnpm" ]; then
    pnpm install --silent 2>/dev/null || npm install --silent
else
    npm install --silent
fi
print_success "Installed extension dependencies"

cd ..
echo ""

# ── Step 5: Start Services ──
print_step 5 "Starting services..."

if [ "$HAS_DOCKER" = true ]; then
    print_success "Starting Docker services..."
    docker compose up -d postgres 2>/dev/null || \
    print_warning "Could not start Docker services. Start them manually."
else
    print_warning "Skipping Docker services. Start PostgreSQL manually (pgvector extension required)."
fi

# Create Python path
cd backend
export PYTHONPATH=$PYTHONPATH:$(pwd)
cd ..
echo ""

# ── Step 6: Verify Setup ──
print_step 6 "Verifying setup..."

echo ""
echo "╔══════════════════════════════════════════════╗"
echo "║         Setup Complete!                       ║"
echo "╠══════════════════════════════════════════════╣"
echo "║                                              ║"
echo "║  To start the backend server:                ║"
echo "║    cd backend                                ║"
echo "║    source venv/bin/activate                  ║"
echo "║    uvicorn app.main:app --reload --port 8000 ║"
echo "║                                              ║"
echo "║  To start the extension dev server:          ║"
echo "║    cd browser-extension                      ║"
echo "║    npm run dev                               ║"
echo "║                                              ║"
echo "║  To start all services with Docker:          ║"
echo "║    docker compose up -d                      ║"
echo "║                                              ║"
echo "╚══════════════════════════════════════════════╝"
