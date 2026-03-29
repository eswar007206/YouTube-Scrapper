import { Button } from "@/components/ui/button";
import { Download } from "lucide-react";

interface CompletionPanelProps {
  totalVideos: number;
  csvGenerated: boolean;
  markdownGenerated: boolean;
  onDownloadCsv: () => void;
  onDownloadMarkdown: () => void;
  onReset: () => void;
}

const CompletionPanel = ({
  totalVideos,
  csvGenerated,
  markdownGenerated,
  onDownloadCsv,
  onDownloadMarkdown,
  onReset,
}: CompletionPanelProps) => {
  const formatsGenerated = [
    csvGenerated && "CSV",
    markdownGenerated && "Markdown",
  ].filter(Boolean);

  return (
    <section className="animate-fade-in-up">
      <div className="rounded-lg border border-border bg-surface-elevated p-6">
        <div className="space-y-6">
          {/* Success Header */}
          <div className="flex items-center gap-3">
            <div className="status-dot complete" />
            <span className="text-sm font-medium text-foreground">
              抽出完了
            </span>
          </div>

          {/* Summary */}
          <div className="p-4 rounded-md bg-background border border-divider">
            <h3 className="text-sm font-medium text-foreground mb-3">概要</h3>
            <dl className="space-y-2 text-sm">
              <div className="flex items-center justify-between">
                <dt className="text-text-secondary">処理した動画の総数</dt>
                <dd className="font-mono text-foreground">{totalVideos.toLocaleString()}</dd>
              </div>
              <div className="flex items-center justify-between">
                <dt className="text-text-secondary">生成された出力形式</dt>
                <dd className="text-foreground">{formatsGenerated.join(", ")}</dd>
              </div>
            </dl>
          </div>

          {/* Download Buttons */}
          <div className="flex flex-col sm:flex-row gap-3">
            {csvGenerated && (
              <Button
                variant="download"
                size="lg"
                onClick={onDownloadCsv}
                className="flex-1"
              >
                <Download className="w-4 h-4" />
                CSVをダウンロード
              </Button>
            )}
            {markdownGenerated && (
              <Button
                variant="download"
                size="lg"
                onClick={onDownloadMarkdown}
                className="flex-1"
              >
                <Download className="w-4 h-4" />
                Markdownをダウンロード
              </Button>
            )}
          </div>

          {/* Reset */}
          <div className="pt-4 border-t border-divider">
            <button
              onClick={onReset}
              className="text-sm text-text-secondary hover:text-foreground transition-colors duration-200"
            >
              ← 新しい抽出を開始
            </button>
          </div>
        </div>
      </div>
    </section>
  );
};

export default CompletionPanel;
