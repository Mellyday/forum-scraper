import React from 'react';

interface ResultDisplayProps {
  markdown: string;
  title: string;
  assetBundle?: { filename: string; content_type: string; base64_data: string } | null;
}

export const ResultDisplay: React.FC<ResultDisplayProps> = ({ markdown, title, assetBundle }) => {
  const handleDownload = () => {
    const blob = new Blob([markdown], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${title || 'forum-scrape'}.md`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const handleDownloadZip = () => {
    if (!assetBundle) return;
    const byteChars = atob(assetBundle.base64_data);
    const byteNums = new Array(byteChars.length);
    for (let i = 0; i < byteChars.length; i++) byteNums[i] = byteChars.charCodeAt(i);
    const bytes = new Uint8Array(byteNums);
    const blob = new Blob([bytes], { type: assetBundle.content_type || 'application/zip' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = assetBundle.filename || 'images.zip';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="mt-8 bg-gray-800/50 p-6 rounded-xl shadow-lg border border-gray-700">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-2xl font-bold text-gray-200">Scraped Content</h2>
        <div className="flex gap-3">
          {assetBundle && (
            <button
              onClick={handleDownloadZip}
              className="py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-gray-900 focus:ring-blue-500 transition duration-300"
            >
              Download images.zip
            </button>
          )}
          <button
            onClick={handleDownload}
            className="py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-green-600 hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-gray-900 focus:ring-green-500 transition duration-300"
          >
            Download .md
          </button>
        </div>
      </div>
      <pre className="w-full h-96 p-4 bg-gray-900 border border-gray-600 rounded-md overflow-auto whitespace-pre-wrap break-words text-gray-300 font-mono text-sm">
        <code>{markdown}</code>
      </pre>
    </div>
  );
};
