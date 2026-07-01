const STATE_LABEL = {
  queued: "Queued",
  extracting: "Reading PDF",
  searching: "Looking up prices",
  done: "Complete",
  error: "Halted",
};

export default function StatusPanel({ status, progress, total, doneCount, materials, error, onReset }) {
  const processing = ["queued", "extracting", "searching"].includes(status);

  return (
    <div className="panel">
      {processing && <div className="scan" />}

      <div className="panel__head">
        <span className={`state ${status === "error" ? "is-error" : status === "done" ? "is-done" : ""}`}>
          {STATE_LABEL[status] || status}
        </span>
        {progress && <span className="panel__progress">· {progress}</span>}
        {status === "error" && (
          <>
            <span className="spacer" />
            <button className="link" onClick={onReset}>Start over</button>
          </>
        )}
      </div>

      {status === "error" ? (
        <div className="error-block">
          <div className="title">Processing halted</div>
          <div>{error || "Something went wrong while processing the file."}</div>
        </div>
      ) : materials && materials.length > 0 ? (
        <div className="parts-wrap">
          <table className="parts">
            <thead>
              <tr>
                <th>#</th>
                <th>Material</th>
                <th>Specification</th>
                <th>Qty</th>
                <th>Unit</th>
                <th>Est. price</th>
                <th>Supplier</th>
              </tr>
            </thead>
            <tbody>
              {materials.map((m, i) => (
                <tr
                  key={i}
                  className={processing && i >= doneCount ? "is-pending" : ""}
                >
                  <td className="num">{String(i + 1).padStart(2, "0")}</td>
                  <td>{m.name}</td>
                  <td className="spec">{m.specification || "—"}</td>
                  <td>{m.quantity || "—"}</td>
                  <td>{m.unit || "—"}</td>
                  <td className="price">{m.price || "—"}</td>
                  <td className="supplier">{m.supplier || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="hint-block">
          {status === "extracting" || status === "queued"
            ? "Reading the document and identifying each material. Parts will appear here as they're recognized."
            : "Working…"}
        </div>
      )}
    </div>
  );
}
