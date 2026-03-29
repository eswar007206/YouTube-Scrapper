const Header = () => {
  return (
    <header className="border-b border-border">
      <div className="container max-w-4xl mx-auto px-4 py-6 sm:py-8">
        <h1 className="text-xl sm:text-2xl font-semibold tracking-tight text-foreground">
          YouTube Research Data Extractor
        </h1>
        <p className="mt-1.5 text-sm text-text-secondary">
          YouTubeビデオからメタデータとコメントを研究分析用に抽出
        </p>
      </div>
    </header>
  );
};

export default Header;
