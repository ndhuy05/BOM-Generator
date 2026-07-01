export default function Uploader({ file, onSelect, onUpload, uploading, disabled }) {
  function handleDrop(e) {
    e.preventDefault();
    const f = e.dataTransfer.files?.[0];
    if (f) onSelect(f);
  }

  function handlePick(e) {
    const f = e.target.files?.[0];
    if (f) onSelect(f);
  }

  return (
    <div>
      <label
        className="dropzone"
        onDragOver={(e) => e.preventDefault()}
        onDrop={handleDrop}
      >
        <input
          type="file"
          accept="application/pdf,.pdf"
          onChange={handlePick}
          hidden
        />
        <div className="dropzone__icon">{file ? "▣ FILE READY" : "⊕"}</div>
        <div className="dropzone__title">
          {file ? (
            <span className="dropzone__file">{file.name}</span>
          ) : (
            "Drop a BOM PDF here"
          )}
        </div>
        <div className="dropzone__hint faint">
          {file
            ? `${(file.size / 1024).toFixed(0)} KB · click to pick another`
            : "or click to browse · PDF, up to 25 MB"}
        </div>
      </label>

      <button
        className="btn btn--primary btn--block"
        onClick={onUpload}
        disabled={!file || disabled}
      >
        {uploading ? "Uploading…" : "Generate spreadsheet →"}
      </button>
    </div>
  );
}
