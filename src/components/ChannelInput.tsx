import { useState, useEffect } from "react";
import { cn } from "@/lib/utils";
import { ChevronDown, ChevronUp } from "lucide-react";

interface ChannelInputProps {
  channelUrl: string;
  onChannelUrlChange: (value: string) => void;
  startDate: string;
  onStartDateChange: (value: string) => void;
  endDate: string;
  onEndDateChange: (value: string) => void;
  topN: number | null;
  onTopNChange: (value: number | null) => void;
  bottomN: number | null;
  onBottomNChange: (value: number | null) => void;
  daysFilter: number | null;
  onDaysFilterChange: (value: number | null) => void;
  disabled?: boolean;
}

const validateChannelUrl = (url: string): boolean => {
  if (!url.trim()) return false;
  const patterns = [
    /^https?:\/\/(www\.)?youtube\.com\/(c\/|channel\/|@)[\w-]+/,
    /^https?:\/\/(www\.)?youtube\.com\/user\/[\w-]+/,
  ];
  return patterns.some((pattern) => pattern.test(url));
};

const ChannelInput = ({
  channelUrl,
  onChannelUrlChange,
  startDate,
  onStartDateChange,
  endDate,
  onEndDateChange,
  topN,
  onTopNChange,
  bottomN,
  onBottomNChange,
  daysFilter,
  onDaysFilterChange,
  disabled,
}: ChannelInputProps) => {
  const [touched, setTouched] = useState(false);
  const [showFilters, setShowFilters] = useState(false);
  const isValid = validateChannelUrl(channelUrl);
  const showError = touched && channelUrl.trim() !== "" && !isValid;

  useEffect(() => {
    if (channelUrl) setTouched(true);
  }, [channelUrl]);

  return (
    <section className="space-y-6 animate-fade-in-up" style={{ animationDelay: "0.1s" }}>
      {/* Channel URL */}
      <div>
        <h2 className="text-base font-medium text-foreground mb-4">
          チャンネルURL
        </h2>
        <div className="space-y-2">
          <input
            type="url"
            value={channelUrl}
            onChange={(e) => onChannelUrlChange(e.target.value)}
            onBlur={() => setTouched(true)}
            disabled={disabled}
            placeholder="https://youtube.com/@channel or https://youtube.com/channel/..."
            className={cn(
              "input-research",
              showError && "border-destructive focus:border-destructive focus:ring-destructive"
            )}
          />
          <div className="flex items-center justify-between min-h-[20px]">
            {showError && (
              <p className="text-xs text-destructive animate-fade-in">
                有効なYouTubeチャンネルのURLを入力してください
              </p>
            )}
            {isValid && channelUrl.trim() !== "" && (
              <p className="text-xs text-muted-foreground animate-fade-in">
                ✓ Valid URL
              </p>
            )}
          </div>
        </div>
      </div>

      {/* Date Range */}
      <div>
        <h2 className="text-base font-medium text-foreground mb-4">
          日付範囲
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm text-text-secondary mb-2">
              開始日
            </label>
            <input
              type="date"
              value={startDate}
              onChange={(e) => onStartDateChange(e.target.value)}
              disabled={disabled}
              className="input-research"
            />
          </div>
          <div>
            <label className="block text-sm text-text-secondary mb-2">
              終了日
            </label>
            <input
              type="date"
              value={endDate}
              onChange={(e) => onEndDateChange(e.target.value)}
              disabled={disabled}
              className="input-research"
            />
          </div>
        </div>
      </div>

      {/* Optional Filters */}
      <div className="border-t border-divider pt-4">
        <button
          type="button"
          onClick={() => setShowFilters(!showFilters)}
          disabled={disabled}
          className="flex items-center gap-2 text-sm text-text-secondary hover:text-foreground transition-colors duration-200"
        >
          {showFilters ? (
            <ChevronUp className="w-4 h-4" />
          ) : (
            <ChevronDown className="w-4 h-4" />
          )}
          オプションフィルター
        </button>

        {showFilters && (
          <div className="mt-4 space-y-4 animate-fade-in">
            <p className="text-xs text-text-tertiary">
              日付範囲内のすべての動画を取得するには、両方とも空のままにしてください
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm text-text-secondary mb-2">
                  日数の範囲 (過去N日間)
                </label>
                <input
                  type="number"
                  value={daysFilter ?? ""}
                  onChange={(e) =>
                    onDaysFilterChange(e.target.value ? parseInt(e.target.value, 10) : null)
                  }
                  disabled={disabled}
                  placeholder="例: 30 (過去30日間)"
                  min={1}
                  max={30}
                  className="input-research"
                />
              </div>
              <div></div> {/* Spacer */}
              <div></div> {/* Spacer if needed or just remove div */}
            </div>
          </div>
        )}
      </div>
    </section>
  );
};

export default ChannelInput;
export { validateChannelUrl };
