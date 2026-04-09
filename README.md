# Product Dashboard - Full-Stack Assessment

A high-performance data table application that handles 100,000+ product records with instantaneous response times.

## Tech Stack

- **Backend**: FastAPI (Python 3.12) with async SQLAlchemy
- **Frontend**: Next.js 15 with TypeScript, TanStack Table, Tailwind CSS
- **Database**: PostgreSQL 16
- **Cache**: Redis 7
- **Deployment**: Docker Compose

## Quick Start

```bash
docker compose up --build
```

Once all services are running:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

The backend will automatically seed 100,000 product records on first startup (~30-60 seconds).

## Architecture Decisions

### Backend

- **Async all the way**: Using `asyncpg` with SQLAlchemy's async engine ensures non-blocking database I/O. The connection pool is configured with 20 connections and 10 overflow to handle concurrent requests efficiently.
- **Server-side pagination**: Rather than loading all 100K records, the API returns paginated results (default 50 per page). This keeps response payloads small and memory usage predictable.
- **Redis caching**: Query results are cached with a 60-second TTL. The cache key is derived from the full set of query parameters, so different filter/sort/page combinations each get their own cache entry.
- **Database indexes**: Indexes on `category`, `price`, `name`, `brand`, and `rating` columns ensure that filtering and sorting operations remain fast regardless of dataset size.
- **Batch seeding**: The 100K records are inserted in batches of 5,000 using bulk insert operations, keeping memory usage low during seeding.

### Frontend

- **Virtual scrolling**: Using `@tanstack/react-virtual` to only render visible rows in the viewport. This means the DOM contains ~20-30 rows at any time instead of 50+, keeping the UI responsive.
- **Debounced search**: Search input is debounced at 300ms to avoid firing API requests on every keystroke while still feeling instant to the user.
- **TanStack Table**: Provides a headless table implementation with built-in sorting state management, column sizing, and row models - all without locking into a specific UI framework.
- **Standalone Next.js output**: The production build uses Next.js standalone output mode, creating a minimal server bundle ideal for Docker deployment.

## Performance Optimizations

| Technique | Impact |
|-----------|--------|
| Async PostgreSQL (asyncpg) | Non-blocking DB queries, handles concurrent requests |
| Redis query caching (60s TTL) | Sub-millisecond response for repeated queries |
| Database column indexes | Fast filtering and sorting on indexed columns |
| Server-side pagination | Small, predictable response payloads (~50 records) |
| Virtual scrolling | Only ~20-30 DOM rows regardless of page size |
| Debounced search (300ms) | Reduces unnecessary API calls during typing |
| Multi-stage Docker build | Minimal production image size |
| Connection pooling | Reuses DB connections across requests |

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/products` | List products with filtering, sorting, pagination |
| GET | `/api/products/{id}` | Get single product by ID |
| GET | `/api/products/categories` | List all categories |
| GET | `/api/health` | Health check |

### Query Parameters for `/api/products`

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `page` | int | 1 | Page number |
| `page_size` | int | 50 | Items per page (max 100) |
| `search` | string | - | Search in name and brand |
| `category` | string | - | Filter by category |
| `sort_by` | string | id | Sort column |
| `sort_order` | string | asc | Sort direction (asc/desc) |
| `min_price` | float | - | Minimum price filter |
| `max_price` | float | - | Maximum price filter |

## UI/UX Considerations

- **Loading skeletons**: Table rows show animated skeleton placeholders during data fetching, preventing layout shift.
- **Error handling with retry**: API errors display a clear message with a retry button rather than a blank screen.
- **Responsive design**: The layout adapts from mobile to desktop. Filters stack vertically on small screens and align horizontally on larger ones.
- **Clickable product names**: Each product name links to a detail page, providing a natural drill-down experience.
- **Visual stock indicators**: Stock levels are color-coded (red for out of stock, orange for low stock) for quick scanning.
- **Star ratings**: Visual star icons make ratings scannable at a glance.
- **Sticky table headers**: Column headers remain visible while scrolling through data.
- **Sort indicators**: Arrows on column headers show the current sort state, with a subtle inactive indicator on unsorted columns.

## Docker Setup

The `docker-compose.yml` configures four services:

1. **postgres**: PostgreSQL 16 with persistent volume and health check
2. **redis**: Redis 7 with health check
3. **backend**: FastAPI server, waits for healthy postgres and redis before starting
4. **frontend**: Next.js production server, depends on backend

All services communicate through Docker's internal network. The backend connects to postgres and redis using service names as hostnames.

## Reflection

Given more time, I would focus on two areas:

**Full-text search**: The current search uses SQL `ILIKE` with wildcard patterns, which works but doesn't scale as elegantly as a dedicated search solution. Integrating PostgreSQL's built-in full-text search with `tsvector`/`tsquery` or adding Elasticsearch would provide relevance-ranked results, typo tolerance, and better performance on large text fields.

**Infinite scroll with cursor-based pagination**: The current offset-based pagination works well but has known performance characteristics on very large offsets. Switching to cursor-based pagination (using the last seen ID) would provide consistent performance regardless of how deep into the dataset the user scrolls, and combining it with infinite scroll would create a more fluid browsing experience.
