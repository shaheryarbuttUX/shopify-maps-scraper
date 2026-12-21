# shopify-maps-scraper

Scheduled public directory scraper: Shopify agency listings from Google Maps
across US/CA/AE/EU/AU/NZ cities. Runs every 3 hours, 36 queries per run,
rotating through 502 city/term combinations. Output JSONL lands in `out/`.
