const API_BASE_URL = '';

export interface VideoScrapeRequest {
  video_urls: string[];
  output_format: string[];
  comments_limit: number;
  api_keys: string[];
  output_path?: string;
}

export interface ChannelScrapeRequest {
  channel_url: string;
  start_date: string;
  end_date: string;
  output_format: string[];
  comments_limit: number;
  api_keys: string[];
  output_path?: string;
}

export interface PopularityRequest {
  channel_urls: string[];
  output_format: string[];
  api_keys: string[];
  output_path?: string;
  days_filter?: number;
  top_n?: number;
  bottom_n?: number;
}

export interface ScrapeResponse {
  session_id: string;
  message: string;
  using_custom_keys?: boolean;
  custom_key_count?: number;
}

export interface ProgressResponse {
  session_id: string;
  total: number;
  completed: number;
  current_video: string | null;
  status: 'processing' | 'completed' | 'failed' | 'cancelled';
  errors: string[];
  output_path: string | null;
}

export interface KeyValidationResult {
  api_key: string;
  is_valid: boolean;
  error: string | null;
}

export interface ValidateKeysResponse {
  results: KeyValidationResult[];
}

class YouTubeDataAPI {
  private baseURL: string;

  constructor() {
    this.baseURL = API_BASE_URL;
  }

  async scrapeVideos(request: VideoScrapeRequest): Promise<ScrapeResponse> {
    const response = await fetch(`${this.baseURL}/api/scrape/videos`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to start video scraping');
    }

    return response.json();
  }

  async scrapeChannel(request: ChannelScrapeRequest): Promise<ScrapeResponse> {
    const response = await fetch(`${this.baseURL}/api/scrape/channel`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to start channel scraping');
    }

    return response.json();
  }

  async checkPopularity(request: PopularityRequest): Promise<ScrapeResponse> {
    const response = await fetch(`${this.baseURL}/api/scrape/popularity`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to start popularity check');
    }

    return response.json();
  }

  async getProgress(sessionId: string): Promise<ProgressResponse> {
    const response = await fetch(`${this.baseURL}/api/scrape/progress/${sessionId}`);

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to get progress');
    }

    return response.json();
  }

  async stopScraping(sessionId: string): Promise<{ message: string }> {
    const response = await fetch(`${this.baseURL}/api/scrape/stop/${sessionId}`, {
      method: 'POST',
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to stop scraping');
    }

    return response.json();
  }

  async healthCheck(): Promise<boolean> {
    try {
      const response = await fetch(`${this.baseURL}/health`);
      return response.ok;
    } catch {
      return false;
    }
  }

  async validateApiKey(apiKey: string): Promise<KeyValidationResult> {
    const response = await fetch(`${this.baseURL}/api/settings/validate-key`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ api_key: apiKey }),
    });

    if (!response.ok) {
      return {
        api_key: apiKey,
        is_valid: false,
        error: 'Validation request failed',
      };
    }

    return response.json();
  }

  async validateApiKeys(apiKeys: string[]): Promise<ValidateKeysResponse> {
    const response = await fetch(`${this.baseURL}/api/settings/validate-keys`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ api_keys: apiKeys }),
    });

    if (!response.ok) {
      return {
        results: apiKeys.map(key => ({
          api_key: key,
          is_valid: false,
          error: 'Validation request failed',
        })),
      };
    }

    return response.json();
  }
}

export const api = new YouTubeDataAPI();
