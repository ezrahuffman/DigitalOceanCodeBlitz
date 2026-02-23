# URL Shortener API

A simple URL shortening service. Submit a long URL, get a short one back.

---

## Endpoints

### POST /shorten

Creates a short URL.

**Request body:**
```json
{ "url": "https://example.com/some/long/path" }
```

**Response (201):**
```json
{
  "short_code": "aB3xYz",
  "short_url": "https://yourdomain.com/aB3xYz",
  "original_url": "https://example.com/some/long/path",
  "created_at": "2026-02-23T10:00:00Z"
}
```

---

### GET /{short_code}

Redirects to the original URL. Increments the visit counter.

- **301** — redirects to the original URL
- **404** — short code not found

---

### GET /api/urls/{short_code}

Returns metadata about a short URL without redirecting.

**Response (200):**
```json
{
  "id": 1,
  "short_code": "aB3xYz",
  "original_url": "https://example.com/some/long/path",
  "created_at": "2026-02-23T10:00:00Z",
  "visit_count": 42
}
```

- **404** — short code not found
