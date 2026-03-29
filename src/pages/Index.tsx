import { useState, useEffect, useCallback } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { ProgressDisplay } from "@/components/ProgressDisplay";
import { ApiKeyManager } from "@/components/ApiKeyManager";
import { api, type ScrapeResponse, type ProgressResponse } from "@/services/api";
import { Youtube, Calendar, Loader2, TrendingUp, StopCircle } from "lucide-react";
import { useToast } from "@/hooks/use-toast";

export default function Index() {
  const [mode, setMode] = useState<"videos" | "channel" | "popularity">("videos");
  const [videoUrls, setVideoUrls] = useState("");
  const [channelUrl, setChannelUrl] = useState("");
  const [channelUrls, setChannelUrls] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [outputPath, setOutputPath] = useState("");
  const [daysFilter, setDaysFilter] = useState("");
  const [popularityTopN, setPopularityTopN] = useState("");
  const [popularityBottomN, setPopularityBottomN] = useState("");

  // User's custom API keys
  const [userApiKeys, setUserApiKeys] = useState<string[]>([]);
  const [commentsLimit, setCommentsLimit] = useState(100);
  const [scrapeAllComments, setScrapeAllComments] = useState(false);
  const [generateMD, setGenerateMD] = useState(true);
  const [generateCSV, setGenerateCSV] = useState(true);
  const [isProcessing, setIsProcessing] = useState(false);
  const [progress, setProgress] = useState<ProgressResponse | null>(null);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const { toast } = useToast();

  // Handler for API key changes from ApiKeyManager
  const handleApiKeysChange = useCallback((keys: string[]) => {
    setUserApiKeys(keys);
  }, []);

  // Poll progress
  useEffect(() => {
    if (!sessionId) return;

    const interval = setInterval(async () => {
      try {
        const progressData = await api.getProgress(sessionId);
        setProgress(progressData);

        if (progressData.status === 'completed' || progressData.status === 'failed' || progressData.status === 'cancelled') {
          clearInterval(interval);
          setIsProcessing(false);

          if (progressData.status === 'completed') {
            toast({
              title: "スクレイピング完了！",
              description: `${progressData.completed} 本の動画を正常に処理しました。`,
            });
          } else if (progressData.status === 'cancelled') {
            toast({
              title: "スクレイピングがキャンセルされました",
              description: `${progressData.completed} 本の動画が処理されました。`,
            });
          } else {
            toast({
              title: "スクレイピング失敗",
              description: "詳細は下記のエラーを確認してください。",
              variant: "destructive",
            });
          }
        }
      } catch (error) {
        console.error('Error fetching progress:', error);
        // Stop polling on critical errors (like 404/Network Error) to prevent infinite loops
        clearInterval(interval);
        setIsProcessing(false);
        setSessionId(null);
        toast({
          title: "接続が切断されました",
          description: "バックエンドセッションが失われました。ページを更新するか、再試行してください。",
          variant: "destructive",
        });
      }
    }, 1000); // Poll every second

    return () => clearInterval(interval);
  }, [sessionId, toast]);

  const handleSubmit = async () => {
    const outputFormat = [];
    if (generateMD) outputFormat.push("md");
    if (generateCSV) outputFormat.push("csv");

    if (outputFormat.length === 0) {
      toast({
        title: "エラー",
        description: "少なくとも1つの出力形式を選択してください",
        variant: "destructive",
      });
      return;
    }

    // If scrapeAllComments is true, we send a high number or specific flag. 
    // Backend expects an integer. Let's send 1000000 (effectively all) or handle logic.
    // Ideally backend handles -1, but let's stick to a large number for safety unless backend is updated.
    // Checking backend... it uses `min(100, max_comments ...)` in some loops but let's check limits.
    // The user wants "all", so we pass a very large number.
    const finalCommentsLimit = scrapeAllComments ? 100000 : commentsLimit;

    setIsProcessing(true);
    setProgress(null);
    setSessionId(null);

    try {
      let response: ScrapeResponse;

      if (mode === "videos") {
        const urls = videoUrls.split("\n").filter(url => url.trim() !== "");

        if (urls.length === 0) {
          toast({
            title: "エラー",
            description: "少なくとも1つの動画URLを入力してください",
            variant: "destructive",
          });
          setIsProcessing(false);
          return;
        }

        response = await api.scrapeVideos({
          video_urls: urls,
          output_format: outputFormat,
          comments_limit: finalCommentsLimit,
          api_keys: userApiKeys,
          output_path: outputPath || undefined,
        });
      } else if (mode === "channel") {
        if (!channelUrl || !startDate || !endDate) {
          toast({
            title: "エラー",
            description: "すべてのチャンネルスクレイピングフィールドを入力してください",
            variant: "destructive",
          });
          setIsProcessing(false);
          return;
        }

        response = await api.scrapeChannel({
          channel_url: channelUrl,
          start_date: startDate,
          end_date: endDate,
          output_format: outputFormat,
          comments_limit: finalCommentsLimit,
          api_keys: userApiKeys,
          output_path: outputPath || undefined,
        });
      } else {
        // Popularity mode
        const urls = channelUrls.split("\n").filter(url => url.trim() !== "");

        if (urls.length === 0) {
          toast({
            title: "エラー",
            description: "少なくとも1つのチャンネルURLを入力してください",
            variant: "destructive",
          });
          setIsProcessing(false);
          return;
        }

        if (urls.length > 10) {
          toast({
            title: "エラー",
            description: "最大10チャンネルまで指定できます",
            variant: "destructive",
          });
          setIsProcessing(false);
          return;
        }

        response = await api.checkPopularity({
          channel_urls: urls,
          output_format: outputFormat,
          api_keys: userApiKeys,
          output_path: outputPath || undefined,
          days_filter: daysFilter ? Math.min(parseInt(daysFilter), 30) : undefined,
          top_n: popularityTopN ? parseInt(popularityTopN) : undefined,
          bottom_n: popularityBottomN ? parseInt(popularityBottomN) : undefined,
        });
      }

      setSessionId(response.session_id);
      
      // Show key source info in toast
      const keyInfo = response.using_custom_keys 
        ? `🔑 カスタムAPIキー (${response.custom_key_count}個) を使用中`
        : "🔒 デフォルトAPIキーを使用中";
      
      toast({
        title: "スクレイピング開始",
        description: `${response.message}\n${keyInfo}`,
      });
    } catch (error) {
      toast({
        title: "エラー",
        description: error instanceof Error ? error.message : "スクレイピングの開始に失敗しました",
        variant: "destructive",
      });
      setIsProcessing(false);
    }
  };

  const handleStop = async () => {
    // Immediately reset UI state - don't wait for backend
    setIsProcessing(false);
    setProgress(null);
    const oldSessionId = sessionId;
    setSessionId(null);
    
    toast({
      title: "キャンセルしました",
      description: "スクレイピングを停止しました。新しいスクレイピングを開始できます。",
    });

    // Send cancel request to backend in background (fire and forget)
    if (oldSessionId) {
      api.stopScraping(oldSessionId).catch(() => {
        // Ignore errors - we've already reset the UI
      });
    }
  };

  return (
    <div className="min-h-screen bg-background p-8">
      <div className="max-w-4xl mx-auto space-y-8">
        {/* Header */}
        <div className="text-center space-y-2">
          <div className="flex items-center justify-center gap-2">
            <Youtube className="h-8 w-8 text-red-600" />
            <h1 className="text-4xl font-bold">YouTube Data Weaver</h1>
          </div>
          <p className="text-muted-foreground">
            動画データ、メタデータ、キャプション、コメントを抽出
          </p>
        </div>

        {/* API Key Manager */}
        <ApiKeyManager 
          onKeysChange={handleApiKeysChange} 
          disabled={isProcessing}
        />

        {/* Main Scraping Interface */}
        <Card>
          <CardHeader>
            <CardTitle>スクレイピング設定</CardTitle>
          </CardHeader>
          <CardContent>
            <Tabs value={mode} onValueChange={(v) => setMode(v as "videos" | "channel" | "popularity")}>
              <TabsList className="grid w-full grid-cols-3">
                <TabsTrigger value="videos" disabled={isProcessing}>
                  動画URL
                </TabsTrigger>
                <TabsTrigger value="channel" disabled={isProcessing}>
                  チャンネル + 日付範囲
                </TabsTrigger>
                <TabsTrigger value="popularity" disabled={isProcessing}>
                  <TrendingUp className="h-4 w-4 mr-1" />
                  人気度分析
                </TabsTrigger>
              </TabsList>

              <TabsContent value="videos" className="space-y-4">
                <div>
                  <Label htmlFor="video-urls">動画URL（1行に1つ）</Label>
                  <Textarea
                    id="video-urls"
                    placeholder="https://www.youtube.com/watch?v=VIDEO_ID"
                    rows={6}
                    value={videoUrls}
                    onChange={(e) => setVideoUrls(e.target.value)}
                    disabled={isProcessing}
                    className="font-mono text-sm"
                  />
                </div>
              </TabsContent>

              <TabsContent value="channel" className="space-y-4">
                <div>
                  <Label htmlFor="channel-url">チャンネルURL</Label>
                  <Input
                    id="channel-url"
                    placeholder="https://www.youtube.com/@channelname"
                    value={channelUrl}
                    onChange={(e) => setChannelUrl(e.target.value)}
                    disabled={isProcessing}
                  />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="start-date" className="flex items-center gap-2">
                      <Calendar className="h-4 w-4" />
                      開始日
                    </Label>
                    <Input
                      id="start-date"
                      type="date"
                      value={startDate}
                      onChange={(e) => setStartDate(e.target.value)}
                      disabled={isProcessing}
                    />
                  </div>
                  <div>
                    <Label htmlFor="end-date" className="flex items-center gap-2">
                      <Calendar className="h-4 w-4" />
                      終了日
                    </Label>
                    <Input
                      id="end-date"
                      type="date"
                      value={endDate}
                      onChange={(e) => setEndDate(e.target.value)}
                      disabled={isProcessing}
                    />
                  </div>
                </div>
              </TabsContent>

              <TabsContent value="popularity" className="space-y-4">
                <div>
                  <Label htmlFor="channel-urls">チャンネルURL（1行に1つ、最大10）</Label>
                  <Textarea
                    id="channel-urls"
                    placeholder="https://www.youtube.com/@channelname"
                    rows={6}
                    value={channelUrls}
                    onChange={(e) => setChannelUrls(e.target.value)}
                    disabled={isProcessing}
                    className="font-mono text-sm"
                  />
                </div>

                <div className="grid grid-cols-1 gap-4">
                  <div>
                    <Label htmlFor="days-filter">日数の範囲 (最大30日)</Label>
                    <Input
                      id="days-filter"
                      type="number"
                      min="1"
                      max="30"
                      placeholder="例: 30"
                      value={daysFilter}
                      onChange={(e) => setDaysFilter(e.target.value)}
                      disabled={isProcessing}
                    />
                  </div>
                  <div>
                    <Label htmlFor="top-n">人気上位N本 (最大30)</Label>
                    <Input
                      id="top-n"
                      type="number"
                      placeholder="例: 10"
                      value={popularityTopN}
                      onChange={(e) => setPopularityTopN(e.target.value)}
                      disabled={isProcessing}
                    />
                  </div>
                  <div>
                    <Label htmlFor="bottom-n">人気下位N本 (最大30)</Label>
                    <Input
                      id="bottom-n"
                      type="number"
                      placeholder="例: 10"
                      value={popularityBottomN}
                      onChange={(e) => setPopularityBottomN(e.target.value)}
                      disabled={isProcessing}
                    />
                  </div>
                </div>
                <p className="text-sm text-muted-foreground mt-2">
                  指定された期間（デフォルトは過去2日）の動画から、指定された数（デフォルトは30）の人気上位・下位動画を分析します。
                </p>
              </TabsContent>
            </Tabs>

            {/* Output Folder Selection */}
            <div className="mt-6 space-y-2">
              <Label htmlFor="output-path">出力フォルダ</Label>
              <Input
                id="output-path"
                placeholder="デフォルト: プロジェクトのoutputフォルダ"
                value={outputPath}
                onChange={(e) => setOutputPath(e.target.value)}
                disabled={isProcessing}
              />
              <p className="text-sm text-muted-foreground">
                空白の場合、プロジェクトのoutputフォルダに保存されます。カスタムパスを指定する場合は、フルパスを入力してください（例: C:\Users\username\Documents\output）
              </p>
            </div>

            {/* Options */}
            <div className="mt-6 space-y-4">
              {mode !== "popularity" && (
                <div className="space-y-2">
                  <Label htmlFor="comments-limit">スクレイピングするコメント数</Label>
                  <div className="flex items-center space-x-2 mb-2">
                    <Checkbox
                      id="scrape-all-comments"
                      checked={scrapeAllComments}
                      onCheckedChange={(checked) => setScrapeAllComments(checked as boolean)}
                      disabled={isProcessing}
                    />
                    <label
                      htmlFor="scrape-all-comments"
                      className="text-sm font-medium leading-none peer-disabled:cursor-not-allowed peer-disabled:opacity-70"
                    >
                      利用可能なすべてのコメントをスクレイピング
                    </label>
                  </div>

                  {!scrapeAllComments && (
                    <div className="flex items-center gap-2">
                      <span className="text-sm text-muted-foreground">上限:</span>
                      <Input
                        id="comments-limit"
                        type="number"
                        min="0"
                        max="10000"
                        value={commentsLimit}
                        onChange={(e) => setCommentsLimit(parseInt(e.target.value) || 0)}
                        disabled={isProcessing}
                        className="w-32"
                      />
                      <span className="text-sm text-muted-foreground">コメント</span>
                    </div>
                  )}
                </div>
              )}

              <div className="space-y-2">
                <Label>出力形式</Label>
                <div className="flex gap-4">
                  <div className="flex items-center space-x-2">
                    <Checkbox
                      id="generate-md"
                      checked={generateMD}
                      onCheckedChange={(checked) => setGenerateMD(checked as boolean)}
                      disabled={isProcessing}
                    />
                    <label
                      htmlFor="generate-md"
                      className="text-sm font-medium leading-none peer-disabled:cursor-not-allowed peer-disabled:opacity-70"
                    >
                      Markdown (.md) を生成
                    </label>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Checkbox
                      id="generate-csv"
                      checked={generateCSV}
                      onCheckedChange={(checked) => setGenerateCSV(checked as boolean)}
                      disabled={isProcessing}
                    />
                    <label
                      htmlFor="generate-csv"
                      className="text-sm font-medium leading-none peer-disabled:cursor-not-allowed peer-disabled:opacity-70"
                    >
                      CSV サマリーを生成
                    </label>
                  </div>
                </div>
              </div>
            </div>

            {/* Submit Button */}
            <div className="mt-6">
              <Button
                className="w-full"
                size="lg"
                onClick={handleSubmit}
                disabled={isProcessing}
              >
                {isProcessing ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    処理中...
                  </>
                ) : mode === "popularity" ? (
                  <>
                    <TrendingUp className="mr-2 h-4 w-4" />
                    人気度をチェック
                  </>
                ) : (
                  <>
                    <Youtube className="mr-2 h-4 w-4" />
                    スクレイピング開始
                  </>
                )}
              </Button>
            </div>

            {/* Dedicated Cancel Button - Only visible during processing */}
            {isProcessing && (
              <div className="mt-3">
                <Button
                  className="w-full"
                  size="lg"
                  variant="destructive"
                  onClick={handleStop}
                >
                  <StopCircle className="mr-2 h-5 w-5" />
                  キャンセル
                </Button>
              </div>
            )}

          </CardContent>
        </Card>

        {/* Progress Display */}
        <ProgressDisplay progress={progress} isLoading={isProcessing} />
      </div>
    </div>
  );
}
