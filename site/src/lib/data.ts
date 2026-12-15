/**
 * Build-time data loader for the latest crawl run.
 *
 * The JSON files under ../data/latest/ are exported by
 * `crawler/scripts/export_for_site.py` and imported directly here so Vite
 * inlines their contents at build time. This is more reliable than reading
 * from disk via __dirname/path.resolve, which broke under production builds
 * because the bundled module runs from a different cwd than the source tree.
 */

import summaryJson from '../data/latest/summary.json';
import countriesJson from '../data/latest/countries.json';
import sitesJson from '../data/latest/sites.json';
import fieldsJson from '../data/latest/fields.json';
import cdnJson from '../data/latest/cdn.json';
import c2paJson from '../data/latest/c2pa.json';
import dstJson from '../data/latest/dst.json';
import scoringJson from '../data/latest/scoring.json';
import historyJson from '../data/latest/history.json';
import historyBySiteJson from '../data/latest/history_by_site.json';
import historyByCountryJson from '../data/latest/history_by_country.json';
import runsIndexJson from '../data/latest/runs_index.json';
import countryNamesJson from '../data/latest/countries_names.json';
import fieldsBySiteJson from '../data/latest/fields_by_site.json';
import historyFieldsBySiteJson from '../data/latest/history_fields_by_site.json';
import c2paBySiteJson from '../data/latest/c2pa_by_site.json';
import dstBySiteJson from '../data/latest/dst_by_site.json';
import samplesBySiteJson from '../data/latest/samples_by_site.json';
import aiPolicyJson from '../data/latest/ai_policy.json';

export interface Summary {
  run_id: string | null;
  started_at: string | null;
  ended_at: string | null;
  site_count_attempted: number;
  site_count_succeeded: number;
  site_count_robots_blocked: number;
  article_count: number;
  image_count: number;
  global_mean_score: number;
  images_with_iptc: number;
  images_with_c2pa: number;
  pct_with_iptc: number;
  pct_with_c2pa: number;
}

export type C2paOutcome = 'valid' | 'modified' | 'expired' | 'untrusted_issuer' | 'other_invalid';

export interface DstUriRow {
  uri: string;
  term: string | null;
  bucket: string;
  images: number;
}

export interface DstBucketRow {
  bucket: string;
  images: number;
}

export interface DstData {
  image_count_total: number;
  image_count_valid: number;
  images_with_dst_iptc: number;
  images_with_dst_c2pa: number;
  pct_with_dst_iptc: number;
  by_bucket_iptc: DstBucketRow[];
  by_bucket_c2pa: DstBucketRow[];
  by_uri_iptc: DstUriRow[];
  by_uri_c2pa: DstUriRow[];
}

export interface C2paData {
  image_count_total: number;
  image_count_with_c2pa: number;
  pct_with_c2pa: number;
  by_outcome: { outcome: C2paOutcome; images: number }[];
  by_signer: { signer: string; images: number }[];
  by_validation_state: { state: string; images: number }[];
  top_sites: {
    site_id: string;
    site_name: string;
    country: string;
    images_with_c2pa: number;
    images_analysed: number;
    pct_with_c2pa: number;
  }[];
}

export interface Country {
  country: string;
  /** Every publisher we track there, whatever happened when we crawled it. */
  site_count: number;
  /** Publishers that yielded images this run — the ones behind mean_score. */
  scored_site_count: number;
  mean_score: number;
}

export interface Site {
  site_id: string;
  site_name: string;
  url: string;
  country: string;
  category: string;
  status: string;
  block_phase: 'discovery' | 'article' | null;
  block_vendor: string | null;
  block_http_codes: Record<string, number>;
  discovery_strategy: string;
  sitemap_url_used: string | null;
  articles_sampled: number;
  images_analysed: number;
  mean_iptc_score: number;
  pct_with_iptc: number;
  cdn_breakdown: Record<string, number>;
}

export interface SiteFieldStat {
  field: string;
  present: number;
  total: number;
  pct: number;
  scored: boolean;
}

export interface FieldStat {
  field: string;
  present: number;
  total: number;
  pct: number;
  weight: number;
  weight_pct: number;
  scored: boolean;
}

export interface CdnByProvider {
  provider: string;
  images: number;
  stripped: number;
  pct_stripped: number;
}

export interface CdnData {
  providers: Record<string, number>;
  by_provider: CdnByProvider[];
}

export interface HistoryPoint {
  run_id: string;
  started_at: string;
  site_count: number;
  image_count: number;
  mean_score: number;
  images_with_iptc: number;
  pct_with_iptc: number;
  images_with_c2pa: number;
  pct_with_c2pa: number;
  c2pa_outcomes: Partial<Record<C2paOutcome, number>>;
}

export interface RunFile {
  name: string;
  size_bytes: number;
}

export interface RunIndexEntry {
  run_id: string;
  started_at: string | null;
  ended_at: string | null;
  site_count_attempted: number;
  site_count_succeeded: number;
  image_count: number;
  directory: string;
  files: RunFile[];
}

export function getSummary(): Summary {
  return summaryJson as Summary;
}

export function getCountries(): Country[] {
  return countriesJson as Country[];
}

export function getSites(): Site[] {
  return sitesJson as Site[];
}

export function getFields(): FieldStat[] {
  return fieldsJson as FieldStat[];
}

export function getCdn(): CdnData {
  return cdnJson as CdnData;
}

export function getC2pa(): C2paData {
  return c2paJson as C2paData;
}

export function getDst(): DstData {
  return dstJson as DstData;
}

export interface AiPolicySignal {
  key: string;
  scope: 'site' | 'image';
  label: string;
  note: string;
  num: number;
  denom: number;
  pct: number;
  // Date of a robots.txt-only scan newer than the crawl, when one supplied the figure.
  checked_on?: string | null;
}

export interface AiPolicyBot {
  ua: string;
  operator: string;
  blocked: number;
  total: number;
  pct_blocked: number;
}

export interface AiPolicyBucket {
  range: string;
  lo: number;
  hi: number;
  count: number;
  pct: number;
}

export interface AiPolicyConvergence {
  a: string;
  b: string;
  a_count: number;
  both: number;
  pct: number;
}

export interface AiPolicyData {
  n_sites: number;
  n_images: number;
  signals: AiPolicySignal[];
  ai_bots: AiPolicyBot[];
  block_buckets: AiPolicyBucket[];
  convergence: AiPolicyConvergence[];
  // Per-signal list of sites carrying that signal. Schema varies per signal —
  // see /ai-policy/[signal].astro for the per-key column choice.
  by_signal: Record<string, Array<{ site_id: string; site_name: string; country: string } & Record<string, unknown>>>;
}

export function getAiPolicy(): AiPolicyData {
  return aiPolicyJson as AiPolicyData;
}

export interface ScoredField {
  label: string;
  aliases: string[];
  weight: number;
}
export interface TrackedField {
  label: string;
  aliases: string[];
}
export interface ScoringConfig {
  scored_fields: ScoredField[];
  tracked_fields: TrackedField[];
  total_weight: number;
}

export function getScoring(): ScoringConfig {
  return scoringJson as ScoringConfig;
}

export function getHistory(): HistoryPoint[] {
  return historyJson as HistoryPoint[];
}

export function getRunsIndex(): RunIndexEntry[] {
  return runsIndexJson as RunIndexEntry[];
}

export interface SeriesPoint { x: string; y: number; }

export function getSiteHistory(siteId: string): SeriesPoint[] {
  return ((historyBySiteJson as Record<string, SeriesPoint[]>)[siteId]) ?? [];
}

export interface CountrySeriesPoint extends SeriesPoint { n: number; }

export function getCountryHistory(cc: string): SeriesPoint[] {
  return ((historyByCountryJson as Record<string, CountrySeriesPoint[]>)[cc]) ?? [];
}

/**
 * A country enters the rankings only when more than this many of its
 * publishers were scored in that run. One or two publishers make a country's
 * mean that publisher's score, so a single site can top the table. Raise it
 * as coverage per country grows.
 */
export const MIN_RANKED_SITES = 3;

/**
 * A publisher enters the Top sites ranking only with at least this many
 * images analysed. Two lucky photographs once put ETtoday fifth in the world
 * (October 2026); a ranking that gets quoted needs a real sample behind it.
 */
export const MIN_RANKED_IMAGES = 10;

export interface CountryRank {
  country: string;
  rank: number;
  score: number;
  n: number;
}

export interface RankedRun {
  started_at: string;
  ranks: CountryRank[];
}

/**
 * Country rankings for every run, oldest first, each restricted to countries
 * with more than MIN_RANKED_SITES scored publishers *in that run* — so a
 * country that dips below the bar one month drops out rather than being
 * ranked on a thinner sample. Ties share a rank (1, 2, 2, 4).
 */
export function getCountryRankings(): RankedRun[] {
  const all = historyByCountryJson as Record<string, CountrySeriesPoint[]>;
  const byRun = new Map<string, { country: string; score: number; n: number }[]>();
  for (const [country, series] of Object.entries(all)) {
    for (const p of series) {
      if (p.n <= MIN_RANKED_SITES) continue;
      if (!byRun.has(p.x)) byRun.set(p.x, []);
      byRun.get(p.x)!.push({ country, score: p.y, n: p.n });
    }
  }
  return [...byRun.keys()].sort().map(started_at => {
    const rows = byRun.get(started_at)!.sort((a, b) => b.score - a.score || a.country.localeCompare(b.country));
    const ranks: CountryRank[] = [];
    rows.forEach((r, i) => {
      const tied = i > 0 && r.score === rows[i - 1].score;
      ranks.push({ ...r, rank: tied ? ranks[i - 1].rank : i + 1 });
    });
    return { started_at, ranks };
  });
}

/**
 * Movement since the previous run: positive = climbed. null = not ranked last
 * run (new to the table, or newly over the bar), so there is nothing to
 * compare against.
 */
export interface RankMove {
  rank: number;
  prevRank: number | null;
  delta: number | null;
}

export function getLatestCountryRanks(): { ranks: Map<string, RankMove>; prevRun: string | null } {
  const runs = getCountryRankings();
  const latest = runs[runs.length - 1];
  const prev = runs.length > 1 ? runs[runs.length - 2] : null;
  const prevByCc = new Map(prev?.ranks.map(r => [r.country, r.rank]) ?? []);
  const ranks = new Map<string, RankMove>();
  for (const r of latest?.ranks ?? []) {
    const prevRank = prevByCc.get(r.country) ?? null;
    ranks.set(r.country, { rank: r.rank, prevRank, delta: prevRank === null ? null : prevRank - r.rank });
  }
  return { ranks, prevRun: prev?.started_at ?? null };
}

/**
 * Every publisher's score for one run, as a plain array.
 *
 * Drawn from the per-site history, which only records publishers that actually
 * yielded at least one image — you cannot have a score without images, and a
 * publisher we reached but got no pictures from would otherwise land in the
 * zero bucket alongside publishers who genuinely embed nothing. That makes this
 * count slightly smaller than `site_count_succeeded`; the charts say so.
 */
export function getScoresForRun(startedAt: string): number[] {
  const all = historyBySiteJson as Record<string, SeriesPoint[]>;
  const out: number[] = [];
  for (const series of Object.values(all)) {
    const hit = series.find(p => p.x === startedAt);
    if (hit) out.push(hit.y);
  }
  return out;
}

/** As getScoresForRun, but one value per country (mean of its publishers). */
export function getCountryScoresForRun(startedAt: string): number[] {
  const all = historyByCountryJson as Record<string, SeriesPoint[]>;
  const out: number[] = [];
  for (const series of Object.values(all)) {
    const hit = series.find(p => p.x === startedAt);
    if (hit) out.push(hit.y);
  }
  return out;
}

export function getSiteFieldStats(siteId: string): SiteFieldStat[] {
  return ((fieldsBySiteJson as Record<string, SiteFieldStat[]>)[siteId]) ?? [];
}

export function getSiteFieldHistory(siteId: string): Record<string, SeriesPoint[]> {
  return ((historyFieldsBySiteJson as Record<string, Record<string, SeriesPoint[]>>)[siteId]) ?? {};
}

export interface SiteC2paData {
  image_count_with_c2pa: number;
  by_outcome: { outcome: C2paOutcome; images: number }[];
  by_signer: { signer: string; images: number }[];
  by_validation_state: { state: string; images: number }[];
}

export function getSiteC2pa(siteId: string): SiteC2paData | null {
  return (c2paBySiteJson as Record<string, SiteC2paData>)[siteId] ?? null;
}

export interface SiteDstData {
  images_with_dst_iptc: number;
  images_with_dst_c2pa: number;
  by_bucket_iptc: DstBucketRow[];
  by_bucket_c2pa: DstBucketRow[];
  by_uri_iptc: DstUriRow[];
  by_uri_c2pa: DstUriRow[];
}

export function getSiteDst(siteId: string): SiteDstData | null {
  return (dstBySiteJson as Record<string, SiteDstData>)[siteId] ?? null;
}

export interface SampleRow {
  article_url: string;
  title: string | null;
  publication_date: string | null;
  article_http_status: number | null;
  image_url?: string;
  image_http_status?: number | null;
  iptc_score?: number;
  has_exif?: boolean;
  has_iptc_iim?: boolean;
  has_iptc_xmp?: boolean;
  has_c2pa?: boolean;
  c2pa_signer?: string | null;
  c2pa_validation_status?: string | null;
  c2pa_failure_codes?: string[];
  /** "embedded" | "remote" (crawls from 2026-12 on). */
  c2pa_manifest_location?: 'embedded' | 'remote' | null;
  /** XMP dcterms:provenance URL, recorded even when fetching it failed. */
  c2pa_remote_manifest_url?: string | null;
  /** Why a referenced remote manifest wasn't read (http_403, timeout, …). */
  c2pa_remote_fetch_error?: string | null;
  cdn_provider?: string;
  cdn_optimizer_active?: string | null;
  mime_type?: string | null;
  width?: number | null;
  height?: number | null;
  file_size_bytes?: number | null;
  dst_iptc?: string | null;
  dst_c2pa?: string[];
  /** digitalSourceType URIs from every manifest in the C2PA provenance tree
   * (crawls from 2026-12 on). */
  dst_c2pa_tree?: string[] | null;
  /** Strongest AI level declared anywhere in the tree (crawls from 2026-12 on). */
  c2pa_ai_level?: C2paAiLevel | null;
  /** Field labels (from scoring.yaml) that ARE present on this image.
   * Anything absent from this list is missing — the page diffs against the
   * full ScoringConfig.scored_fields + tracked_fields lists. */
  present_fields?: string[];
  /** Raw exiftool key/value pairs from the IPTC + XMP groups for this image.
   * Values may be strings, numbers, or lists; the page stringifies them for
   * display. {} when the image carried nothing. */
  metadata?: Record<string, unknown>;
}

export type C2paAiLevel = 'generated' | 'contains' | 'algorithmic' | 'none-declared';

export const C2PA_AI_LEVEL_LABEL: Record<C2paAiLevel, string> = {
  generated: 'AI-generated',
  contains: 'Contains AI',
  algorithmic: 'Algorithmic',
  'none-declared': 'None declared',
};

/**
 * Source types to show for a C2PA image: the whole provenance tree when the
 * crawl recorded it, else the active manifest only (runs before 2026-12).
 */
export function c2paSourceTypes(s: SampleRow): string[] {
  return s.dst_c2pa_tree ?? s.dst_c2pa ?? [];
}

/**
 * The image's AI level as the crawler recorded it. Runs before 2026-12 have
 * none, so it is derived from the active manifest's source types with the
 * crawler's rules (pmd_crawler.dst.ai_level_for_dst) — without the tree, a
 * generated element placed as a component can't be told apart.
 */
export function c2paAiLevel(s: SampleRow): C2paAiLevel | null {
  if (!s.has_c2pa) return null;
  if (s.c2pa_ai_level) return s.c2pa_ai_level;
  const rank: C2paAiLevel[] = ['none-declared', 'algorithmic', 'contains', 'generated'];
  let best: C2paAiLevel = 'none-declared';
  for (const uri of s.dst_c2pa ?? []) {
    const term = uri.replace(/\/+$/, '').split('/').pop() ?? '';
    const level: C2paAiLevel =
      term === 'trainedAlgorithmicMedia' ? 'generated'
      : term === 'compositeWithTrainedAlgorithmicMedia' || term === 'compositeSynthetic' ? 'contains'
      : term === 'algorithmicallyEnhanced' || term === 'algorithmicMedia' ? 'algorithmic'
      : 'none-declared';
    if (rank.indexOf(level) > rank.indexOf(best)) best = level;
  }
  return best;
}

/**
 * What the site shows in the "AI declared" column. The crawler's level stops
 * at `none-declared`, which covers both "no source type at all" and "a source
 * type we don't classify yet" (digitalCapture, the C2PA `empty` term, film
 * scans, anything unknown). The page splits those, so a declared
 * non-AI source type is never shown as if nothing was declared.
 */
export type C2paAiDisplay = 'generated' | 'contains' | 'algorithmic' | 'other' | 'none';

export const C2PA_AI_DISPLAY_ORDER: C2paAiDisplay[] = ['generated', 'contains', 'algorithmic', 'other', 'none'];

export const C2PA_AI_DISPLAY_LABEL: Record<C2paAiDisplay, string> = {
  generated: 'AI-generated',
  contains: 'Contains AI',
  algorithmic: 'Algorithmic',
  other: 'Other source type',
  none: 'None declared',
};

export function c2paAiDisplay(s: SampleRow): C2paAiDisplay | null {
  const level = c2paAiLevel(s);
  if (level === null) return null;
  if (level !== 'none-declared') return level;
  return c2paSourceTypes(s).length > 0 ? 'other' : 'none';
}

/**
 * The remote C2PA manifest an image points at, if any: as recorded by the
 * crawler, or (older runs) straight from the stored XMP dcterms:provenance tag.
 */
export function c2paRemoteManifestUrl(s: SampleRow): string | null {
  if (s.c2pa_remote_manifest_url) return s.c2pa_remote_manifest_url;
  const v = s.metadata?.['XMP-dcterms:Provenance'];
  return typeof v === 'string' && v.trim() ? v.trim() : null;
}

const REMOTE_FETCH_ERROR_LABEL: Record<string, string> = {
  timeout: 'timed out',
  network: 'network error',
  too_large: 'manifest too large',
  not_https: 'not an HTTPS URL, so not fetched',
  unreadable: 'fetched, but not a readable manifest for this image',
};

export function c2paRemoteFetchErrorLabel(code: string): string {
  const http = /^http_(\d{3})$/.exec(code);
  return http ? `server returned HTTP ${http[1]}` : REMOTE_FETCH_ERROR_LABEL[code] ?? code;
}

export function getSiteSamples(siteId: string): SampleRow[] {
  return ((samplesBySiteJson as Record<string, SampleRow[]>)[siteId]) ?? [];
}

export function scoreClass(score: number): string {
  if (score < 25) return 'low';
  if (score < 60) return 'mid';
  return '';
}

// Country-code → display name. Comes from config/countries.yaml via
// export_for_site.py; editing the YAML and re-exporting is the supported
// way to add a label. The fallback to `cc` is for any country that has
// publishers but isn't (yet) in the config — the UI will at least show
// the code rather than crashing.
const COUNTRY_NAMES = countryNamesJson as Record<string, string>;

export function countryName(cc: string): string {
  return COUNTRY_NAMES[cc] ?? cc;
}

export function categoryLabel(cat: string): string {
  return cat.replace(/-/g, ' ');
}

// IPTC PLUS Data Mining (XMP-plus:DataMining) value on a sampled image, or
// null when the image doesn't carry it. Values are PLUS vocabulary codes such
// as DMI-PROHIBITED-AIMLTRAINING (sometimes as the full ns.useplus.org URI).
export function plusDataMining(s: SampleRow): string | null {
  const v = s.metadata?.['XMP-plus:DataMining'];
  if (v == null || v === '') return null;
  return Array.isArray(v) ? v.map(String).join(', ') : String(v);
}

// Short code for a PLUS Data Mining value: strips the vocabulary URI prefix.
export function plusDataMiningCode(v: string): string {
  return v.replace(/^https?:\/\/ns\.useplus\.org\/ldf\/vocab\//, '');
}

// Whether a sampled image declares a Digital Source Type anywhere: in its
// IPTC XMP block or in its C2PA provenance.
export function hasDst(s: SampleRow): boolean {
  return Boolean(s.dst_iptc) || c2paSourceTypes(s).length > 0;
}

// The vocabulary term at the end of a DST URI (e.g. trainedAlgorithmicMedia).
export function dstTerm(uri: string): string {
  return uri.replace(/\/+$/, '').split('/').pop() ?? uri;
}
