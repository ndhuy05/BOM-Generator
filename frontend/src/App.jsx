import { useEffect, useMemo, useRef, useState } from "react";
import { uploadPdf, getJob, downloadUrl } from "./api.js";
import Uploader from "./components/Uploader.jsx";
import StatusPanel from "./components/StatusPanel.jsx";
import DownloadRow from "./components/DownloadRow.jsx";

const POLL_MS = 1500;

const STAGES = [
  { n: "01", label: "Extract" },
  { n: "02", label: "Analyze" },
  { n: "03", label: "Research" },
  { n: "04", label: "Export" },
];

/**
 * Map a backend job status to which pipeline stage is active.
 * queued/extracting -> 0 (Extract), searching -> 2 (Research),
 * done -> 4 (all complete), error -> -1.
 */
function activeStageIndex(status) {
  switch (status) {
    case "queued":
    case "extracting":
      return 0;
    case "searching":
      return 2;
    case "done":
      return STAGES.length; // past the last
    default:
      return -1;
  }
}

function makeDrawingNumber() {
  // Pseudo drawing number — looks the part, no real sequence.
  const seg = () => Math.floor(100 + Math.random() * 899);
  return `BOM-${seg()}-${seg()}`;
}

export default function App() {
  const [file, setFile] = useState(null);
  const [jobId, setJobId] = useState(null);
  const [job, setJob] = useState(null);
  const [error, setError] = useState(null);
  const [uploading, setUploading] = useState(false);
  const timerRef = useRef(null);
  const drawingNo = useMemo(makeDrawingNumber, []);

  useEffect(() => {
    if (!jobId) return;
    let cancelled = false;

    async function poll() {
      try {
        const data = await getJob(jobId);
        if (cancelled) return;
        setJob(data);
        if (data.status === "done" || data.status === "error") {
          clearInterval(timerRef.current);
          timerRef.current = null;
        }
      } catch (err) {
        if (cancelled) return;
        setError(err.message);
        clearInterval(timerRef.current);
        timerRef.current = null;
      }
    }

    poll();
    timerRef.current = setInterval(poll, POLL_MS);
    return () => {
      cancelled = true;
      if (timerRef.current) clearInterval(timerRef.current);
      timerRef.current = null;
    };
  }, [jobId]);

  async function handleUpload() {
    if (!file) return;
    setError(null);
    setUploading(true);
    setJob(null);
    try {
      const { job_id } = await uploadPdf(file);
      setJobId(job_id);
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
    }
  }

  function reset() {
    setFile(null);
    setJobId(null);
    setJob(null);
    setError(null);
  }

  const hasJob = Boolean(jobId && job);
  const stageIdx = hasJob ? activeStageIndex(job.status) : 0;
  const showStages = hasJob || uploading;

  return (
    <div className="sheet">
      {/* ---- Title block (signature header) ---- */}
      <header className="titleblock">
        <div className="titleblock__main">
          <div className="titleblock__ident">
            <span className="eyebrow">Procurement / Bill of Materials</span>
            <h1 className="titleblock__title">BOM Generator</h1>
            <p className="titleblock__sub">
              Drop a materials PDF. We read it, look up each part, and hand back
              a priced spreadsheet.
            </p>
          </div>
          <div className="titleblock__dwg">
            <span className="small">Drawing No.</span>
            <span className="num">{drawingNo}</span>
            <span className="small">Sheet 01 / 01</span>
          </div>
        </div>
        <div className="titleblock__meta">
          <div><span className="k">Material</span><span className="v">PDF Input</span></div>
          <div><span className="k">Process</span><span className="v">Extract · Analyze · Research</span></div>
          <div><span className="k">Output</span><span className="v">.xlsx</span></div>
          <div><span className="k">Rev</span><span className="v">A</span></div>
        </div>
      </header>

      {/* ---- Pipeline ---- */}
      {showStages && (
        <div className="pipeline" aria-hidden="true">
          {STAGES.map((s, i) => {
            const cls =
              i < stageIdx ? "is-done" : i === stageIdx ? "is-active" : "";
            return (
              <div key={s.n} className={`pipeline__stage ${cls}`} data-n={s.n}>
                {s.label}
              </div>
            );
          })}
        </div>
      )}

      {/* ---- Idle: uploader ---- */}
      {!hasJob && (
        <Uploader
          file={file}
          onSelect={setFile}
          onUpload={handleUpload}
          uploading={uploading}
          disabled={uploading}
        />
      )}

      {error && (
        <div className="error-block" style={{ marginTop: 22 }}>
          <div className="title">Upload failed</div>
          <div>{error}</div>
        </div>
      )}

      {/* ---- Processing / result ---- */}
      {hasJob && (
        <>
          <StatusPanel
            status={job.status}
            progress={job.progress}
            total={job.total}
            doneCount={job.done_count}
            materials={job.materials}
            error={job.error}
            onReset={reset}
          />
          {job.status === "done" && (
            <DownloadRow href={downloadUrl(jobId)} total={job.total} />
          )}
          {job.status === "error" && (
            <div className="row">
              <button className="btn btn--primary" onClick={reset}>
                Try another file
              </button>
            </div>
          )}
        </>
      )}

      <footer className="footnote">
        <span>Generated locally · live web pricing</span>
        <span>Pricing is best-effort — verify the source link in each row</span>
      </footer>
    </div>
  );
}
