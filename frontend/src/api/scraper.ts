import api from './index'

export interface ScraperStatus {
  task_id: string | null
  status: string
  total: number
  completed: number
  failed: number
  progress: number
  message: string
  is_running: boolean
}

export interface DatabaseStats {
  total_count: number
  quantified_count: number
  detected_count: number
  expected_count: number
}

export interface StartScraperParams {
  count: number
  start_from?: number
}

export interface HealthCheckResult {
  status: 'ok' | 'warning' | 'error'
  message: string
}

export async function startScraper(params: StartScraperParams): Promise<{ task_id: string; message: string }> {
  const response = await api.post('/scraper/start', params)
  return response.data
}

export async function getScraperStatus(): Promise<ScraperStatus> {
  const response = await api.get<ScraperStatus>('/scraper/status')
  return response.data
}

export async function getDatabaseStats(): Promise<DatabaseStats> {
  const response = await api.get<DatabaseStats>('/scraper/stats')
  return response.data
}

export async function clearData(): Promise<{ message: string }> {
  const response = await api.delete('/scraper/data')
  return response.data
}

export async function checkHmdbHealth(): Promise<HealthCheckResult> {
  const response = await api.get<HealthCheckResult>('/scraper/health')
  return response.data
}
