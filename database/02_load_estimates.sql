-- Loads the AI estimates made in Colab. Safe to run twice.
-- A record that already has an estimate keeps it, because the pipeline's is newer.
CREATE TEMP TABLE estimates_file (cve_id text, published date, description text, predicted_severity text, confidence real);
\copy estimates_file FROM '/results/predictions_unscored.csv' WITH (FORMAT csv, HEADER true)

INSERT INTO silver.ai_estimates (cve_id, estimated_severity, confidence, estimated_at)
SELECT cve_id, predicted_severity, confidence, '2026-12-24 04:43+00'   -- when Colab made the file
FROM estimates_file
ON CONFLICT (cve_id) DO NOTHING;
