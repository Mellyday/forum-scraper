export interface ScrapeRequest {
  thread_url: string;
  pages: number[];
  op_username?: string;
  only_op_posts: boolean;
  download_images: boolean;
  max_title_length: number;
}

export async function scrapeThread(req: ScrapeRequest) {
  const resp = await fetch('/api/scrape', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(req),
  });
  if (!resp.ok) {
    const text = await resp.text();
    throw new Error(`Scrape failed: ${resp.status} ${text}`);
  }
  return resp.json();
}
