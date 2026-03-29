import { cn } from "@/lib/utils";

interface OutputOptionsProps {
  csvEnabled: boolean;
  onCsvChange: (value: boolean) => void;
  markdownEnabled: boolean;
  onMarkdownChange: (value: boolean) => void;
  disabled?: boolean;
}

const OutputOptions = ({
  csvEnabled,
  onCsvChange,
  markdownEnabled,
  onMarkdownChange,
  disabled,
}: OutputOptionsProps) => {
  return (
    <section className="animate-fade-in-up" style={{ animationDelay: "0.2s" }}>
      <h2 className="text-base font-medium text-foreground mb-4">
        出力形式
      </h2>
      <div className="space-y-3">
        <label
          className={cn(
            "flex items-start gap-3 cursor-pointer",
            disabled && "opacity-50 cursor-not-allowed"
          )}
        >
          <input
            type="checkbox"
            checked={csvEnabled}
            onChange={(e) => onCsvChange(e.target.checked)}
            disabled={disabled}
            className="mt-1 w-4 h-4 rounded border-border text-foreground focus:ring-foreground focus:ring-offset-0"
          />
          <div>
            <span className="text-sm font-medium text-foreground">CSV</span>
            <p className="text-xs text-text-tertiary mt-0.5">
              スプレッドシートでの概要と比較のための構造化データ
            </p>
          </div>
        </label>

        <label
          className={cn(
            "flex items-start gap-3 cursor-pointer",
            disabled && "opacity-50 cursor-not-allowed"
          )}
        >
          <input
            type="checkbox"
            checked={markdownEnabled}
            onChange={(e) => onMarkdownChange(e.target.checked)}
            disabled={disabled}
            className="mt-1 w-4 h-4 rounded border-border text-foreground focus:ring-foreground focus:ring-offset-0"
          />
          <div>
            <span className="text-sm font-medium text-foreground">Markdown (.md)</span>
            <p className="text-xs text-text-tertiary mt-0.5">
              詳細分析用の動画ごとの構造化研究データ
            </p>
          </div>
        </label>
      </div>
    </section>
  );
};

export default OutputOptions;
