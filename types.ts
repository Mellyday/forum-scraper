export interface ImageResult {
  id: string;
  source_url: string;
  final_url?: string | null;
  filename?: string | null;
  status: string;
  error?: string | null;
}

export interface PostResult {
  author: string;
  posted_at?: string | null;
  permalink?: string | null;
  markdown: string;
  images: ImageResult[];
}

export interface PageResult {
  page_number: number;
  markdown: string;
  posts: PostResult[];
}

export interface AssetBundle {
  filename: string;
  content_type: string;
  base64_data: string;
}

export interface ScrapeResponse {
  title: string;
  combined_markdown: string;
  pages: PageResult[];
  asset_bundle?: AssetBundle | null;
  detected_op?: string | null;
  warnings: string[];
}
