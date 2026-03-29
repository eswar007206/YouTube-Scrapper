import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Switch } from "@/components/ui/switch";
import { 
  Key, 
  Plus, 
  Trash2, 
  Eye, 
  EyeOff, 
  CheckCircle2, 
  XCircle,
  Loader2,
  Info
} from "lucide-react";
import {
  Tooltip,
  TooltipContent,
  TooltipProvider,
  TooltipTrigger,
} from "@/components/ui/tooltip";
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible";
import { useToast } from "@/hooks/use-toast";
import { api } from "@/services/api";

const MAX_KEYS = 5;
const STORAGE_KEY = "youtube_data_weaver_api_keys";
const USE_CUSTOM_KEYS_STORAGE = "youtube_data_weaver_use_custom_keys";

interface ApiKey {
  id: string;
  value: string;
  isValid: boolean | null; // null = not validated yet
  isValidating: boolean;
}

interface ApiKeyManagerProps {
  onKeysChange: (keys: string[]) => void;
  disabled?: boolean;
}

export function ApiKeyManager({ onKeysChange, disabled = false }: ApiKeyManagerProps) {
  const [apiKeys, setApiKeys] = useState<ApiKey[]>([]);
  const [showKeys, setShowKeys] = useState(false);
  const [isOpen, setIsOpen] = useState(false);
  const [useCustomKeys, setUseCustomKeys] = useState(false);
  const [newKeyValue, setNewKeyValue] = useState("");
  const { toast } = useToast();

  // Load keys from localStorage on mount
  useEffect(() => {
    const savedKeys = localStorage.getItem(STORAGE_KEY);
    const savedUseCustomKeys = localStorage.getItem(USE_CUSTOM_KEYS_STORAGE);
    
    if (savedKeys) {
      try {
        const parsed = JSON.parse(savedKeys);
        setApiKeys(parsed.map((key: { id: string; value: string }) => ({
          ...key,
          isValid: null,
          isValidating: false
        })));
      } catch (e) {
        console.error("Failed to parse saved API keys:", e);
      }
    }
    
    if (savedUseCustomKeys) {
      setUseCustomKeys(savedUseCustomKeys === "true");
    }
  }, []);

  // Save keys to localStorage and notify parent when keys change
  useEffect(() => {
    const keysToSave = apiKeys.map(({ id, value }) => ({ id, value }));
    localStorage.setItem(STORAGE_KEY, JSON.stringify(keysToSave));
    localStorage.setItem(USE_CUSTOM_KEYS_STORAGE, String(useCustomKeys));
    
    // Only send valid keys to parent if useCustomKeys is enabled
    if (useCustomKeys) {
      const validKeys = apiKeys
        .filter(k => k.value.trim() !== "")
        .map(k => k.value);
      onKeysChange(validKeys);
    } else {
      onKeysChange([]);
    }
  }, [apiKeys, useCustomKeys, onKeysChange]);

  const generateId = () => `key_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;

  const addKey = () => {
    if (apiKeys.length >= MAX_KEYS) {
      toast({
        title: "最大数に達しました",
        description: `最大${MAX_KEYS}個のAPIキーを追加できます`,
        variant: "destructive",
      });
      return;
    }

    if (!newKeyValue.trim()) {
      toast({
        title: "エラー",
        description: "APIキーを入力してください",
        variant: "destructive",
      });
      return;
    }

    // Check for duplicates
    if (apiKeys.some(k => k.value === newKeyValue.trim())) {
      toast({
        title: "重複エラー",
        description: "このAPIキーは既に追加されています",
        variant: "destructive",
      });
      return;
    }

    const newKey: ApiKey = {
      id: generateId(),
      value: newKeyValue.trim(),
      isValid: null,
      isValidating: false
    };

    setApiKeys([...apiKeys, newKey]);
    setNewKeyValue("");
    
    toast({
      title: "APIキーを追加しました",
      description: "新しいAPIキーが追加されました",
    });

    // Auto-validate the new key
    validateKey(newKey.id, newKey.value);
  };

  const removeKey = (id: string) => {
    setApiKeys(apiKeys.filter(k => k.id !== id));
    toast({
      title: "APIキーを削除しました",
      description: "APIキーが削除されました",
    });
  };

  const validateKey = async (id: string, value: string) => {
    if (!value.trim()) return;

    setApiKeys(prev => prev.map(k => 
      k.id === id ? { ...k, isValidating: true } : k
    ));

    try {
      // Use backend endpoint to validate the key
      const result = await api.validateApiKey(value);
      
      setApiKeys(prev => prev.map(k => 
        k.id === id ? { ...k, isValid: result.is_valid, isValidating: false } : k
      ));

      if (!result.is_valid) {
        toast({
          title: "無効なAPIキー",
          description: result.error || "このAPIキーは無効です。正しいキーを入力してください。",
          variant: "destructive",
        });
      } else {
        toast({
          title: "APIキーを検証しました",
          description: "APIキーは有効です",
        });
      }
    } catch (error) {
      // Fallback: Try direct validation if backend is not available
      try {
        const response = await fetch(
          `https://www.googleapis.com/youtube/v3/videos?part=id&id=dQw4w9WgXcQ&key=${value}`
        );
        const isValid = response.ok;
        
        setApiKeys(prev => prev.map(k => 
          k.id === id ? { ...k, isValid, isValidating: false } : k
        ));

        if (!isValid) {
          toast({
            title: "無効なAPIキー",
            description: "このAPIキーは無効です。正しいキーを入力してください。",
            variant: "destructive",
          });
        }
      } catch {
        setApiKeys(prev => prev.map(k => 
          k.id === id ? { ...k, isValid: false, isValidating: false } : k
        ));
      }
    }
  };

  const maskKey = (key: string) => {
    if (key.length <= 8) return "••••••••";
    return key.substring(0, 4) + "••••••••" + key.substring(key.length - 4);
  };

  const validKeysCount = apiKeys.filter(k => k.isValid === true).length;
  const totalKeysCount = apiKeys.length;

  return (
    <Collapsible open={isOpen} onOpenChange={setIsOpen}>
      <Card className="border-dashed">
        <CollapsibleTrigger asChild>
          <CardHeader className="cursor-pointer hover:bg-muted/50 transition-colors">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Key className="h-5 w-5 text-muted-foreground" />
                <CardTitle className="text-base">APIキー設定</CardTitle>
                {totalKeysCount > 0 && (
                  <Badge variant={useCustomKeys ? "default" : "secondary"}>
                    {validKeysCount}/{totalKeysCount} キー
                  </Badge>
                )}
              </div>
              <div className="flex items-center gap-2">
                {useCustomKeys ? (
                  <Badge variant="outline" className="text-green-600 border-green-600">
                    カスタムキー使用中
                  </Badge>
                ) : (
                  <Badge variant="outline" className="text-blue-600 border-blue-600">
                    デフォルトキー使用中
                  </Badge>
                )}
              </div>
            </div>
            <CardDescription>
              独自のYouTube Data APIキーを設定して使用できます（最大{MAX_KEYS}個）
            </CardDescription>
          </CardHeader>
        </CollapsibleTrigger>
        
        <CollapsibleContent>
          <CardContent className="space-y-4">
            {/* Toggle to use custom keys */}
            <div className="flex items-center justify-between p-3 bg-muted/50 rounded-lg">
              <div className="flex items-center gap-2">
                <Label htmlFor="use-custom-keys" className="font-medium">
                  カスタムAPIキーを使用する
                </Label>
                <TooltipProvider>
                  <Tooltip>
                    <TooltipTrigger>
                      <Info className="h-4 w-4 text-muted-foreground" />
                    </TooltipTrigger>
                    <TooltipContent>
                      <p className="max-w-xs">
                        有効にすると、登録したAPIキーが優先的に使用されます。
                        無効の場合はデフォルトのAPIキーが使用されます。
                      </p>
                    </TooltipContent>
                  </Tooltip>
                </TooltipProvider>
              </div>
              <Switch
                id="use-custom-keys"
                checked={useCustomKeys}
                onCheckedChange={setUseCustomKeys}
                disabled={disabled || apiKeys.length === 0}
              />
            </div>

            {/* Show/Hide toggle */}
            {apiKeys.length > 0 && (
              <div className="flex items-center justify-end gap-2">
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setShowKeys(!showKeys)}
                  disabled={disabled}
                >
                  {showKeys ? (
                    <>
                      <EyeOff className="h-4 w-4 mr-1" />
                      キーを隠す
                    </>
                  ) : (
                    <>
                      <Eye className="h-4 w-4 mr-1" />
                      キーを表示
                    </>
                  )}
                </Button>
              </div>
            )}

            {/* Existing keys list */}
            <div className="space-y-2">
              {apiKeys.map((key, index) => (
                <div
                  key={key.id}
                  className="flex items-center gap-2 p-2 bg-muted/30 rounded-md"
                >
                  <span className="text-sm text-muted-foreground w-6">
                    {index + 1}.
                  </span>
                  <div className="flex-1 font-mono text-sm truncate">
                    {showKeys ? key.value : maskKey(key.value)}
                  </div>
                  <div className="flex items-center gap-1">
                    {key.isValidating ? (
                      <Loader2 className="h-4 w-4 animate-spin text-muted-foreground" />
                    ) : key.isValid === true ? (
                      <TooltipProvider>
                        <Tooltip>
                          <TooltipTrigger>
                            <CheckCircle2 className="h-4 w-4 text-green-500" />
                          </TooltipTrigger>
                          <TooltipContent>有効なAPIキー</TooltipContent>
                        </Tooltip>
                      </TooltipProvider>
                    ) : key.isValid === false ? (
                      <TooltipProvider>
                        <Tooltip>
                          <TooltipTrigger>
                            <XCircle className="h-4 w-4 text-red-500" />
                          </TooltipTrigger>
                          <TooltipContent>無効なAPIキー</TooltipContent>
                        </Tooltip>
                      </TooltipProvider>
                    ) : null}
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-8 w-8 text-destructive hover:text-destructive"
                      onClick={() => removeKey(key.id)}
                      disabled={disabled}
                    >
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              ))}
            </div>

            {/* Add new key */}
            {apiKeys.length < MAX_KEYS && (
              <div className="flex gap-2">
                <Input
                  placeholder="YouTube Data API キーを入力..."
                  value={newKeyValue}
                  onChange={(e) => setNewKeyValue(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      addKey();
                    }
                  }}
                  disabled={disabled}
                  className="font-mono"
                />
                <Button
                  onClick={addKey}
                  disabled={disabled || !newKeyValue.trim()}
                  size="icon"
                >
                  <Plus className="h-4 w-4" />
                </Button>
              </div>
            )}

            {/* Info text */}
            <p className="text-xs text-muted-foreground">
              APIキーは
              <a 
                href="https://console.cloud.google.com/apis/credentials" 
                target="_blank" 
                rel="noopener noreferrer"
                className="text-primary underline mx-1"
              >
                Google Cloud Console
              </a>
              から取得できます。キーはブラウザのローカルストレージに保存されます。
            </p>
          </CardContent>
        </CollapsibleContent>
      </Card>
    </Collapsible>
  );
}
