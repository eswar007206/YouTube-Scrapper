import { Progress } from "@/components/ui/progress";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { CheckCircle2, XCircle, Loader2, Ban } from "lucide-react";
import type { ProgressResponse } from "@/services/api";

interface ProgressDisplayProps {
  progress: ProgressResponse | null;
  isLoading: boolean;
}

export function ProgressDisplay({ progress, isLoading }: ProgressDisplayProps) {
  if (!progress && !isLoading) {
    return null;
  }

  if (isLoading && !progress) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Loader2 className="h-5 w-5 animate-spin" />
            初期化中...
          </CardTitle>
        </CardHeader>
      </Card>
    );
  }

  if (!progress) return null;

  const progressPercentage = progress.total > 0
    ? (progress.completed / progress.total) * 100
    : 0;

  const isComplete = progress.status === 'completed';
  const isFailed = progress.status === 'failed';
  const isCancelled = progress.status === 'cancelled';

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          {isComplete && <CheckCircle2 className="h-5 w-5 text-green-600" />}
          {isFailed && <XCircle className="h-5 w-5 text-red-600" />}
          {isCancelled && <Ban className="h-5 w-5 text-orange-500" />}
          {!isComplete && !isFailed && !isCancelled && <Loader2 className="h-5 w-5 animate-spin" />}

          {isComplete ? '完了' : isFailed ? '失敗' : isCancelled ? 'キャンセル済み' : '処理中'}
        </CardTitle>
        <CardDescription>
          {progress.completed} / {progress.total} 本の動画を処理
        </CardDescription>
      </CardHeader>

      <CardContent className="space-y-4">
        {/* Progress Bar */}
        <div className="space-y-2">
          <Progress value={progressPercentage} className="h-2" />
          <p className="text-sm text-muted-foreground text-right">
            {progressPercentage.toFixed(1)}%
          </p>
        </div>

        {/* Current Video */}
        {progress.current_video && !isComplete && !isCancelled && (
          <div className="text-sm">
            <p className="font-medium">現在:</p>
            <p className="text-muted-foreground">{progress.current_video}</p>
          </div>
        )}

        {/* Cancelled Message */}
        {isCancelled && (
          <Alert className="border-orange-500 bg-orange-50">
            <AlertDescription className="text-orange-700">
              処理がキャンセルされました。{progress.completed} 本の動画が処理されました。
            </AlertDescription>
          </Alert>
        )}

        {/* Output Path */}
        {progress.output_path && (isComplete || isCancelled) && (
          <Alert>
            <AlertDescription>
              <p className="font-medium">ファイル保存先:</p>
              <code className="text-xs bg-muted px-2 py-1 rounded mt-1 block">
                {progress.output_path}
              </code>
            </AlertDescription>
          </Alert>
        )}

        {/* Errors */}
        {progress.errors.length > 0 && (
          <div className="space-y-2">
            <p className="text-sm font-medium text-destructive">
              エラー ({progress.errors.length})
            </p>
            <div className="max-h-40 overflow-y-auto space-y-1">
              {progress.errors.map((error, index) => (
                <Alert key={index} variant="destructive" className="py-2">
                  <AlertDescription className="text-xs">
                    {error}
                  </AlertDescription>
                </Alert>
              ))}
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
