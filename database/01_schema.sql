-- BRONZE: records as each source sent them
-- SILVER: cleaned records. All sources are joined on the CVE ID.
-- GOLD:   answers for the dashboard
CREATE SCHEMA bronze;
CREATE SCHEMA silver;
CREATE SCHEMA gold;

-- ---------- BRONZE ----------
CREATE TABLE bronze.cve_raw (
    cve_id     text PRIMARY KEY,
    record     jsonb NOT NULL,
    fetched_at timestamptz NOT NULL DEFAULT now()
);

-- One row per collection. finished_at stays empty if a run fails,
-- so the next run starts from the last run that finished and nothing is lost.
CREATE TABLE bronze.runs (
    run_id       serial PRIMARY KEY,
    date_type    text NOT NULL,          -- 'pub' = first load, 'lastMod' = updates, 'history' = yearly files
    window_start timestamptz NOT NULL,
    window_end   timestamptz NOT NULL,
    started_at   timestamptz NOT NULL DEFAULT now(),
    finished_at  timestamptz,
    records      int
);

-- Known exploited vulnerabilities (CISA KEV), one unchanged record per CVE
CREATE TABLE bronze.kev_raw (
    cve_id     text PRIMARY KEY,
    record     jsonb NOT NULL,
    fetched_at timestamptz NOT NULL DEFAULT now()
);

-- CamCERT gives no permission to reuse its text,
-- so even here we keep only the title, date, link and CVE IDs.
CREATE TABLE bronze.camcert_raw (
    link       text PRIMARY KEY,
    title      text NOT NULL,
    published  timestamptz NOT NULL,
    cve_ids    text[] NOT NULL,
    fetched_at timestamptz NOT NULL DEFAULT now(),
    source     text NOT NULL DEFAULT 'feed'   -- 'feed' = from n8n, 'csv' = from camcert_2026.csv
);

-- ---------- SILVER ----------
-- One row per vulnerability, from NVD.
-- Same rules as train_severity.ipynb: skip rejected records, use the English description,
-- use the CVSS v3 score from NIST if there is one, otherwise the first other organisation's.
CREATE MATERIALIZED VIEW silver.vulnerabilities AS
SELECT cve_id,
       (record->>'published')::timestamp AS published,
       (record->>'lastModified')::timestamp AS last_modified,
       record->>'vulnStatus' AS status,
       description,
       best->'cvssData'->>'baseSeverity' AS severity,
       (best->'cvssData'->>'baseScore')::numeric AS score,
       CASE WHEN best->>'source' = 'nvd@nist.gov' THEN 'NIST'
            WHEN best IS NOT NULL THEN 'Other' END AS scorer,
       -- some records only have a version 4 score; the model does not train on these
       record #>> '{metrics,cvssMetricV40,0,cvssData,baseSeverity}' AS severity_v4,
       (record #>> '{metrics,cvssMetricV40,0,cvssData,baseScore}')::numeric AS score_v4,
       -- true if anyone gave a score in any CVSS version
       EXISTS (SELECT 1 FROM jsonb_object_keys(record->'metrics') k WHERE k LIKE 'cvss%') AS has_score
FROM bronze.cve_raw
CROSS JOIN LATERAL (
    -- \u00a0 and \u202f are special spaces that \s does not match
    SELECT trim(regexp_replace(d->>'value', '[\s\u00a0\u202f]+', ' ', 'g')) AS description
    FROM jsonb_array_elements(record->'descriptions') d
    WHERE d->>'lang' = 'en' LIMIT 1
) text_en
LEFT JOIN LATERAL (
    SELECT m AS best
    FROM jsonb_array_elements(coalesce(record->'metrics'->'cvssMetricV31', '[]')
                           || coalesce(record->'metrics'->'cvssMetricV30', '[]')) WITH ORDINALITY s(m, position)
    ORDER BY (m->>'source' = 'nvd@nist.gov') DESC, position LIMIT 1
) chosen ON true
WHERE record->>'vulnStatus' <> 'Rejected' AND length(description) >= 20;

CREATE UNIQUE INDEX ON silver.vulnerabilities (cve_id);

-- Vendors and products named by the reporting organisation.
-- We use this list because most new records have no product data from NIST.
CREATE MATERIALIZED VIEW silver.vulnerability_products AS
SELECT DISTINCT cve_id, trim(a->>'vendor') AS vendor, trim(a->>'product') AS product
FROM bronze.cve_raw
JOIN silver.vulnerabilities USING (cve_id)
CROSS JOIN jsonb_array_elements(record->'affected') s
CROSS JOIN jsonb_array_elements(s->'affectedData') a
WHERE lower(trim(a->>'vendor')) NOT IN ('', 'n/a', 'unknown');

CREATE INDEX ON silver.vulnerability_products (cve_id);

-- Severity estimates from our DistilBERT model. Never official scores.
CREATE TABLE silver.ai_estimates (
    cve_id             text PRIMARY KEY,
    estimated_severity text NOT NULL CHECK (estimated_severity IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    confidence         real NOT NULL CHECK (confidence BETWEEN 0 AND 1),
    estimated_at       timestamptz NOT NULL DEFAULT now()
);

-- Vulnerabilities that attackers are known to have used, anywhere in the world.
CREATE TABLE silver.known_exploited (
    cve_id     text PRIMARY KEY,
    vendor     text NOT NULL,
    product    text NOT NULL,
    name       text NOT NULL,
    date_added date NOT NULL,             -- when CISA added it, not when attacks began
    ransomware boolean NOT NULL           -- true = known to be used by ransomware groups
);

-- CamCERT alerts, and the CVE IDs in each one (one alert can have many).
CREATE TABLE silver.camcert_alerts (
    link       text PRIMARY KEY,
    alert_code text,                      -- for example CamSA26-43
    title      text NOT NULL,
    published  timestamp NOT NULL         -- UTC, like the NVD dates
);
CREATE TABLE silver.camcert_alert_cves (
    link   text REFERENCES silver.camcert_alerts,
    cve_id text,
    PRIMARY KEY (link, cve_id)            -- the same pair can never be stored twice
);

-- ---------- LOADING ----------
-- n8n gives each function what it downloaded. "ON CONFLICT" means: if the record
-- is already there, update it. So running a load twice never makes duplicates.

-- Input: the whole KEV file. Returns how many records it held.
CREATE FUNCTION silver.load_kev(kev_file jsonb) RETURNS bigint LANGUAGE sql AS $$
    INSERT INTO bronze.kev_raw (cve_id, record)
    SELECT v->>'cveID', v FROM jsonb_array_elements(kev_file->'vulnerabilities') v
    ON CONFLICT (cve_id) DO UPDATE SET record = excluded.record, fetched_at = now();

    INSERT INTO silver.known_exploited
    SELECT cve_id, trim(record->>'vendorProject'), trim(record->>'product'), record->>'vulnerabilityName',
           (record->>'dateAdded')::date, record->>'knownRansomwareCampaignUse' = 'Known'
    FROM bronze.kev_raw
    ON CONFLICT (cve_id) DO UPDATE SET vendor = excluded.vendor, product = excluded.product,
        name = excluded.name, date_added = excluded.date_added, ransomware = excluded.ransomware;

    SELECT count(*) FROM jsonb_array_elements(kev_file->'vulnerabilities');
$$;

-- The same alert can arrive with its link written differently (http, no www, no final slash).
-- This gives every link one form.
CREATE FUNCTION silver.clean_link(link text) RETURNS text LANGUAGE sql IMMUTABLE AS $$
    SELECT 'https://www.' || lower(rtrim(regexp_replace(trim(link), '^(https?://)?(www\.)?|[?&]utm_.*$|#.*$', '', 'gi'), '/')) || '/';
$$;

-- Input: a list of posts, each with title, link, published and text.
-- The text is searched for CVE IDs and then thrown away. Posts without a CVE ID are skipped.
-- An alert we already have is updated, but the csv never overwrites an alert that came from the feed.
-- Returns how many posts were alerts.
CREATE FUNCTION silver.load_camcert(posts jsonb, source text DEFAULT 'feed') RETURNS bigint LANGUAGE sql AS $$
    INSERT INTO bronze.camcert_raw AS old (link, title, published, cve_ids, source)
    SELECT DISTINCT ON (same.link) same.link, trim(post->>'title'), (post->>'published')::timestamptz, ids, load_camcert.source
    FROM jsonb_array_elements(posts) post
    CROSS JOIN LATERAL (
        SELECT array_agg(DISTINCT m[1]) AS ids
        FROM regexp_matches(concat(post->>'title', ' ', post->>'text'), 'CVE-\d{4}-\d{4,}', 'g') m
    ) found
    CROSS JOIN LATERAL (   -- do we have it already? look for the link, then for the alert code
        SELECT coalesce(
            (SELECT r.link FROM bronze.camcert_raw r WHERE r.link = silver.clean_link(post->>'link')),
            (SELECT min(r.link) FROM bronze.camcert_raw r
             WHERE substring(r.title from 'CamSA\d+-\d+') = substring(post->>'title' from 'CamSA\d+-\d+')),
            silver.clean_link(post->>'link')) AS link
    ) same
    WHERE ids IS NOT NULL
    ON CONFLICT (link) DO UPDATE SET title = excluded.title, published = excluded.published,
        cve_ids = excluded.cve_ids, source = excluded.source, fetched_at = now()
    WHERE excluded.source = 'feed' OR old.source = 'csv';

    INSERT INTO silver.camcert_alerts (link, alert_code, title, published)
    SELECT link, substring(title from 'CamSA\d+-\d+'), title, published AT TIME ZONE 'UTC'
    FROM bronze.camcert_raw
    ON CONFLICT (link) DO UPDATE SET alert_code = excluded.alert_code, title = excluded.title,
        published = excluded.published;

    INSERT INTO silver.camcert_alert_cves (link, cve_id)
    SELECT link, unnest(cve_ids) FROM bronze.camcert_raw
    ON CONFLICT DO NOTHING;
    -- if an alert was corrected, drop the CVE IDs it no longer mentions
    DELETE FROM silver.camcert_alert_cves c USING bronze.camcert_raw r
    WHERE c.link = r.link AND c.cve_id <> ALL (r.cve_ids);

    SELECT count(*) FROM jsonb_array_elements(posts) post
    WHERE concat(post->>'title', ' ', post->>'text') ~ 'CVE-\d{4}-\d{4,}';
$$;

-- ---------- GOLD ----------
-- Everything we know about each vulnerability, joined on the CVE ID.
-- Severity = how bad it could be. known_exploited = attackers have really used it.
CREATE VIEW gold.vulnerability_details AS
SELECT v.cve_id, v.published, v.status, v.description,
       coalesce(v.severity, v.severity_v4) AS official_severity,   -- CVSS v3, or v4 if there is no v3
       coalesce(v.score, v.score_v4) AS official_score,
       CASE WHEN v.severity IS NOT NULL THEN 'v3' WHEN v.severity_v4 IS NOT NULL THEN 'v4' END AS cvss_version,
       coalesce(v.scorer, CASE WHEN v.has_score THEN 'Other' END) AS scorer,
       v.has_score,
       e.estimated_severity AS ai_estimate, e.confidence AS ai_confidence,   -- only if nobody has scored it
       k.cve_id IS NOT NULL AS known_exploited
FROM silver.vulnerabilities v
LEFT JOIN silver.ai_estimates e ON e.cve_id = v.cve_id AND NOT v.has_score
LEFT JOIN silver.known_exploited k ON k.cve_id = v.cve_id;

-- Published in the last 30 days
CREATE VIEW gold.new_vulnerabilities AS
SELECT * FROM gold.vulnerability_details WHERE published >= now() - interval '30 days';

-- What was Cambodia warned about, how severe is it, and is it already used by attackers?
-- One row for each CVE ID in each alert.
CREATE VIEW gold.cambodia_alerts AS
SELECT a.alert_code, a.title, a.published AS alert_date, a.link, c.cve_id,
       d.official_severity, d.official_score, d.ai_estimate, d.ai_confidence,
       CASE WHEN d.cve_id IS NULL THEN 'not in our database yet'
            WHEN d.official_severity IS NOT NULL THEN 'official score'
            WHEN d.ai_estimate IS NOT NULL THEN 'AI estimate'
            ELSE 'no score' END AS severity_source,
       k.cve_id IS NOT NULL AS known_exploited, k.ransomware, k.date_added AS exploited_list_date
FROM silver.camcert_alerts a
JOIN silver.camcert_alert_cves c USING (link)
LEFT JOIN gold.vulnerability_details d ON d.cve_id = c.cve_id
LEFT JOIN silver.known_exploited k ON k.cve_id = c.cve_id;

-- Days from NVD publication to the CamCERT alert.
-- Some alerts are monthly round-ups, so this does not show that CamCERT is slow.
CREATE VIEW gold.days_to_alert AS
SELECT a.alert_code, c.cve_id, v.published::date AS nvd_date, a.published::date AS alert_date,
       a.published::date - v.published::date AS days
FROM silver.camcert_alerts a
JOIN silver.camcert_alert_cves c USING (link)
JOIN silver.vulnerabilities v ON v.cve_id = c.cve_id;

CREATE VIEW gold.severity_by_month AS
SELECT date_trunc('month', published)::date AS month,
       coalesce(official_severity, 'No official score') AS severity,
       count(*) AS vulnerabilities
FROM gold.vulnerability_details
GROUP BY 1, 2;

-- Whose products are affected most in the last 30 days?
CREATE VIEW gold.top_vendors AS
SELECT mode() WITHIN GROUP (ORDER BY vendor) AS vendor,   -- most common spelling
       count(DISTINCT cve_id) AS vulnerabilities,
       count(DISTINCT cve_id) FILTER (WHERE official_severity = 'CRITICAL') AS critical,
       count(DISTINCT cve_id) FILTER (WHERE official_severity = 'HIGH') AS high,
       count(DISTINCT cve_id) FILTER (WHERE ai_estimate IN ('HIGH', 'CRITICAL')) AS ai_high_or_critical,
       count(DISTINCT cve_id) FILTER (WHERE known_exploited) AS known_exploited
FROM gold.new_vulnerabilities
JOIN silver.vulnerability_products USING (cve_id)
GROUP BY lower(vendor)
ORDER BY vulnerabilities DESC;

-- Vulnerabilities nobody has scored, with our AI estimate
CREATE VIEW gold.unscored_vulnerabilities AS
SELECT cve_id, published, description, ai_estimate, ai_confidence,
       ai_confidence < 0.50 AS uncertain, known_exploited
FROM gold.vulnerability_details
WHERE NOT has_score;

-- Who scored the new records each day? Shows how few NIST scores itself.
CREATE VIEW gold.daily_counts AS
SELECT published::date AS day,
       CASE WHEN scorer = 'NIST' THEN 'NIST'
            WHEN has_score THEN 'Other organisation'
            ELSE 'No score' END AS scored_by,
       official_severity,
       count(*) AS vulnerabilities
FROM gold.new_vulnerabilities
GROUP BY 1, 2, 3;
