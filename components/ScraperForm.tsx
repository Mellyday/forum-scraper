import React, { useState } from 'react';

interface ScraperFormProps {
  onSubmit: (payload: {
    threadUrl: string;
    pages: number[];
    opUsername?: string;
    onlyOpPosts: boolean;
    downloadImages: boolean;
    maxTitleLength: number;
  }) => void;
  isLoading: boolean;
}

export const ScraperForm: React.FC<ScraperFormProps> = ({ onSubmit, isLoading }) => {
  const [threadUrl, setThreadUrl] = useState('');
  const [pagesInput, setPagesInput] = useState('1');
  const [opUsername, setOpUsername] = useState('');
  const [onlyOpPosts, setOnlyOpPosts] = useState(false);
  const [downloadImages, setDownloadImages] = useState(true);
  const [maxTitleLength, setMaxTitleLength] = useState(80);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!threadUrl.trim()) {
      alert('Please enter a thread URL.');
      return;
    }
    const pages = pagesInput
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean)
      .map((s) => parseInt(s, 10))
      .filter((n) => !isNaN(n) && n > 0);
    if (pages.length === 0) {
      alert('Please provide at least one valid page number.');
      return;
    }
    onSubmit({
      threadUrl: threadUrl.trim(),
      pages,
      opUsername: opUsername.trim() || undefined,
      onlyOpPosts,
      downloadImages,
      maxTitleLength,
    });
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="bg-gray-800/50 p-6 rounded-xl shadow-lg border border-gray-700 space-y-6"
    >
      <div>
        <label htmlFor="threadUrl" className="block text-sm font-medium text-gray-300 mb-2">
          Thread URL
        </label>
        <input
          id="threadUrl"
          type="url"
          value={threadUrl}
          onChange={(e) => setThreadUrl(e.target.value)}
          placeholder="https://forum.example.com/threads/some-thread"
          className="w-full p-3 bg-gray-900 border border-gray-600 rounded-md focus:ring-2 focus:ring-purple-500 focus:border-purple-500 transition duration-200 text-gray-200 text-sm"
          required
          disabled={isLoading}
        />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div>
          <label htmlFor="opUsername" className="block text-sm font-medium text-gray-300 mb-2">
            Original Poster Username (Optional)
          </label>
          <input
            type="text"
            id="opUsername"
            value={opUsername}
            onChange={(e) => setOpUsername(e.target.value)}
            placeholder="e.g., leopard101"
            className="w-full p-3 bg-gray-900 border border-gray-600 rounded-md focus:ring-2 focus:ring-purple-500 focus:border-purple-500 transition duration-200"
            disabled={isLoading}
          />
          <p className="mt-1 text-xs text-gray-500">Fill this in to only scrape posts from a specific author.</p>
        </div>
        <div>
          <label htmlFor="pages" className="block text-sm font-medium text-gray-300 mb-2">
            Pages (comma-separated)
          </label>
          <input
            type="text"
            id="pages"
            value={pagesInput}
            onChange={(e) => setPagesInput(e.target.value)}
            placeholder="e.g., 1,2,3"
            className="w-full p-3 bg-gray-900 border border-gray-600 rounded-md focus:ring-2 focus:ring-purple-500 focus:border-purple-500 transition duration-200"
            disabled={isLoading}
          />
          <p className="mt-1 text-xs text-gray-500">One-based page numbers to fetch.</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <label className="flex items-center gap-2 text-sm text-gray-300">
          <input type="checkbox" checked={onlyOpPosts} onChange={(e) => setOnlyOpPosts(e.target.checked)} disabled={isLoading} />
          Only OP posts
        </label>
        <label className="flex items-center gap-2 text-sm text-gray-300">
          <input type="checkbox" checked={downloadImages} onChange={(e) => setDownloadImages(e.target.checked)} disabled={isLoading} />
          Download images (zip)
        </label>
        <label className="flex items-center gap-2 text-sm text-gray-300">
          <span>Max title length</span>
          <input
            type="number"
            min={16}
            max={160}
            value={maxTitleLength}
            onChange={(e) => setMaxTitleLength(parseInt(e.target.value, 10))}
            className="w-24 p-2 bg-gray-900 border border-gray-600 rounded-md"
            disabled={isLoading}
          />
        </label>
      </div>

      <div className="pt-2">
        <button
          type="submit"
          disabled={isLoading}
          className="w-full flex justify-center items-center py-3 px-6 border border-transparent rounded-md shadow-sm text-base font-medium text-white bg-purple-600 hover:bg-purple-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-gray-900 focus:ring-purple-500 disabled:bg-purple-900 disabled:cursor-not-allowed disabled:opacity-60 transition-all duration-300"
        >
          {isLoading ? 'Scraping...' : 'Start Scraping'}
        </button>
      </div>
    </form>
  );
};
