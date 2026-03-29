import { cn } from "@/lib/utils";

export type ExtractionMode = "single" | "channel";

interface ModeSelectorProps {
  mode: ExtractionMode;
  onModeChange: (mode: ExtractionMode) => void;
  disabled?: boolean;
}

const ModeSelector = ({ mode, onModeChange, disabled }: ModeSelectorProps) => {
  return (
    <section className="animate-fade-in-up">
      <h2 className="text-base font-medium text-foreground mb-4">
        抽出モードを選択
      </h2>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <button
          type="button"
          onClick={() => onModeChange("single")}
          disabled={disabled}
          className={cn(
            "selection-card text-left",
            mode === "single" && "selected",
            disabled && "opacity-50 cursor-not-allowed"
          )}
        >
          <div className="flex items-start gap-3">
            <div
              className={cn(
                "mt-0.5 w-4 h-4 rounded-full border-2 flex items-center justify-center transition-colors duration-200",
                mode === "single"
                  ? "border-foreground"
                  : "border-muted-foreground"
              )}
            >
              {mode === "single" && (
                <div className="w-2 h-2 rounded-full bg-foreground" />
              )}
            </div>
            <div>
              <h3 className="font-medium text-foreground">単一動画</h3>
              <p className="mt-1 text-sm text-text-secondary">
                特定のYouTube動画からデータを抽出
              </p>
            </div>
          </div>
        </button>

        <button
          type="button"
          onClick={() => onModeChange("channel")}
          disabled={disabled}
          className={cn(
            "selection-card text-left",
            mode === "channel" && "selected",
            disabled && "opacity-50 cursor-not-allowed"
          )}
        >
          <div className="flex items-start gap-3">
            <div
              className={cn(
                "mt-0.5 w-4 h-4 rounded-full border-2 flex items-center justify-center transition-colors duration-200",
                mode === "channel"
                  ? "border-foreground"
                  : "border-muted-foreground"
              )}
            >
              {mode === "channel" && (
                <div className="w-2 h-2 rounded-full bg-foreground" />
              )}
            </div>
            <div>
              <h3 className="font-medium text-foreground">チャンネル + 日付範囲</h3>
              <p className="mt-1 text-sm text-text-secondary">
                日付範囲内のチャンネル内のすべての動画からデータを抽出
              </p>
            </div>
          </div>
        </button>
      </div>
    </section>
  );
};

export default ModeSelector;
