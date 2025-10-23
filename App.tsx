import React, { useState } from 'react';
import { ScraperForm } from './components/ScraperForm';
import { ResultDisplay } from './components/ResultDisplay';
import { Spinner } from './components/Spinner';
import { ScrapeResponse } from './types';
import { scrapeThread } from './services/api';

const App: React.FC = () => {
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [markdownResult, setMarkdownResult] = useState<string>('');
  const [title, setTitle] = useState<string>('');
  const [assetBundle, setAssetBundle] = useState<{ filename: string; content_type: string; base64_data: string } | null>(null);

  const handleScrape = async (payload: {
    threadUrl: string;
    pages: number[];
    opUsername?: string;
    onlyOpPosts: boolean;
    downloadImages: boolean;
    maxTitleLength: number;
  }) => {
    setIsLoading(true);
    setError(null);
    setMarkdownResult('');
    setTitle('');
    setAssetBundle(null);

    try {
      const resp: ScrapeResponse = await scrapeThread({
        thread_url: payload.threadUrl,
        pages: payload.pages,
        op_username: payload.opUsername || undefined,
        only_op_posts: payload.onlyOpPosts,
        download_images: payload.downloadImages,
        max_title_length: payload.maxTitleLength,
      });
      setMarkdownResult(resp.combined_markdown);
      setTitle(resp.title);
      if (resp.asset_bundle) setAssetBundle(resp.asset_bundle);
    } catch (err) {
      console.error(err);
      setError(
        err instanceof Error
          ? err.message
          : 'An unknown error occurred during scraping.'
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-900 text-gray-100 font-sans flex flex-col items-center p-4 sm:p-6 lg:p-8">
      <div className="w-full max-w-4xl mx-auto">
        <header className="text-center mb-8">
          <h1 className="text-4xl sm:text-5xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-pink-600">
            Forum Scraper
          </h1>
          <p className="mt-2 text-lg text-gray-400">
            Scrape OP posts, spoilers and images to Markdown.
          </p>
        </header>

        <main>
          <ScraperForm onSubmit={handleScrape} isLoading={isLoading} />

          {isLoading && (
            <div className="mt-8 flex flex-col items-center justify-center">
              <Spinner />
              <p className="mt-4 text-lg text-purple-300 animate-pulse">Scraping…</p>
            </div>
          )}

          {error && (
            <div className="mt-8 p-4 bg-red-900/50 border border-red-500 rounded-lg text-red-300">
              <h3 className="font-bold">Error</h3>
              <p>{error}</p>
            </div>
          )}

          {markdownResult && !isLoading && (
            <ResultDisplay markdown={markdownResult} title={title} assetBundle={assetBundle} />
          )}
        </main>
      </div>
    </div>
  );
};

export default App;
