import { cn } from "@/lib/utils";

export type ProgressStatus =
  | "fetching_metadata"
  | "fetching_comments"
  | "writing_files"
  | "complete";

interface ProgressPanelProps {
  currentStep: ProgressStatus;
  processedCount: number;
  totalCount: number;
  className?: string;
}

const statusLabels: Record<ProgressStatus, string> = {
  fetching_metadata: "動画メタデータを取得中",
  fetching_comments: "コメントを取得中",
  writing_files: "出力ファイルを書き込み中",
  complete: "完了",
};

const ProgressPanel = ({
  currentStep,
  processedCount,
  totalCount,
  className,
}: ProgressPanelProps) => {
  const percentage = totalCount > 0 ? Math.round((processedCount / totalCount) * 100) : 0;

  return (
    <section className={cn("animate-fade-in-up", className)}>
      <div className="rounded-lg border border-border bg-surface-elevated p-6">
        <div className="space-y-4">
          {/* Status Text */}
          <div className="flex items-center gap-3">
            <div className="status-dot processing" />
            <span className="text-sm font-medium text-foreground">
              {statusLabels[currentStep]}
            </span>
          </div>

          {/* Progress Bar */}
          <div className="space-y-2">
            <div className="h-2 w-full rounded-full bg-progress-track overflow-hidden shimmer">
              <div
                className="h-full bg-progress-fill transition-all duration-300 ease-out rounded-full"
                style={{ width: `${percentage}%` }}
              />
            </div>
            <div className="flex items-center justify-between text-xs text-text-secondary">
              <span>
                {processedCount.toLocaleString()} / {totalCount.toLocaleString()} 本の動画を処理
              </span>
              <span>{percentage}%</span>
            </div>
          </div>

          {/* Steps Indicator */}
          <div className="pt-2 border-t border-divider">
            <div className="flex items-center gap-6 text-xs">
              <StepIndicator
                label="メタデータ"
                status={
                  currentStep === "fetching_metadata"
                    ? "active"
                    : currentStep === "fetching_comments" ||
                      currentStep === "writing_files" ||
                      currentStep === "complete"
                      ? "complete"
                      : "pending"
                }
              />
              <StepIndicator
                label="コメント"
                status={
                  currentStep === "fetching_comments"
                    ? "active"
                    : currentStep === "writing_files" || currentStep === "complete"
                      ? "complete"
                      : "pending"
                }
              />
              <StepIndicator
                label="出力"
                status={
                  currentStep === "writing_files"
                    ? "active"
                    : currentStep === "complete"
                      ? "complete"
                      : "pending"
                }
              />
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};

interface StepIndicatorProps {
  label: string;
  status: "pending" | "active" | "complete";
}

const StepIndicator = ({ label, status }: StepIndicatorProps) => {
  return (
    <div className="flex items-center gap-2">
      <div
        className={cn(
          "w-1.5 h-1.5 rounded-full transition-colors duration-200",
          status === "pending" && "bg-muted-foreground/30",
          status === "active" && "bg-foreground animate-pulse",
          status === "complete" && "bg-foreground"
        )}
      />
      <span
        className={cn(
          "transition-colors duration-200",
          status === "pending" && "text-text-tertiary",
          status === "active" && "text-foreground font-medium",
          status === "complete" && "text-text-secondary"
        )}
      >
        {label}
      </span>
    </div>
  );
};

export default ProgressPanel;
