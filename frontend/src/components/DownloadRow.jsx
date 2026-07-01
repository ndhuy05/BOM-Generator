export default function DownloadRow({ href, total }) {
  return (
    <div className="panel">
      <div className="done-row">
        <div className="stamp">
          <span className="big">Approved</span>
          <span className="small">Priced · {total} items</span>
        </div>
        <div>
          <span className="eyebrow">Spreadsheet ready</span>
          <p className="dim" style={{ margin: "4px 0 0" }}>
            Each row carries its source link so you can verify pricing.
          </p>
        </div>
        <span className="spacer" />
        <a className="btn btn--primary" href={href}>
          Download .xlsx ↓
        </a>
      </div>
    </div>
  );
}
