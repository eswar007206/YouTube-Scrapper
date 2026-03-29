import { useState, useEffect } from "react";
import { cn } from "@/lib/utils";

interface SingleVideoInputProps {
  value: string;
  onChange: (value: string) => void;
  disabled?: boolean;
}

const validateYouTubeUrl = (url: string): boolean => {
  if (!url.trim()) return false;
  const patterns = [
    /^https?:\/\/(www\.)?youtube\.com\/watch\?v=[\w-]{11}/,
    /^https?:\/\/youtu\.be\/[\w-]{11}/,
    /^https?:\/\/(www\.)?youtube\.com\/embed\/[\w-]{11}/,
    /^https?:\/\/(www\.)?youtube\.com\/v\/[\w-]{11}/,
  ];
  return patterns.some((pattern) => pattern.test(url));
};

const SingleVideoInput = ({ value, onChange, disabled }: SingleVideoInputProps) => {
  const [touched, setTouched] = useState(false);
  const isValid = validateYouTubeUrl(value);
  const showError = touched && value.trim() !== "" && !isValid;

  useEffect(() => {
    if (value) setTouched(true);
  }, [value]);

  return (
    <section className="animate-fade-in-up" style={{ animationDelay: "0.1s" }}>
      <h2 className="text-base font-medium text-foreground mb-4">
        動画URL
      </h2>
      <div className="space-y-2">
        <input
          type="url"
          value={value}
          onChange={(e) => onChange(e.target.value)}
          onBlur={() => setTouched(true)}
          disabled={disabled}
          placeholder="https://youtube.com/watch?v=..."
          className={cn(
            "input-research",
            showError && "border-destructive focus:border-destructive focus:ring-destructive"
          )}
        />
        <div className="flex items-center justify-between min-h-[20px]">
          {showError && (
            <p className="text-xs text-destructive animate-fade-in">
              有効なYouTube動画のURLを入力してください
            </p>
          )}
          {isValid && value.trim() !== "" && (
            <p className="text-xs text-muted-foreground animate-fade-in">
              ✓ Valid URL
            </p>
          )}
        </div>
      </div>
    </section>
  );
};

export default SingleVideoInput;
export { validateYouTubeUrl };
