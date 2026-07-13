import { useState, useRef } from "react";
import { Upload, FileSpreadsheet, CheckCircle, AlertTriangle, X } from "lucide-react";

export function UploadDataPage() {
  const [files, setFiles] = useState<{ name: string; size: string; status: "success" | "error" | "pending" }[]>([]);
  const [dragging, setDragging] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  function formatSize(bytes: number) {
    if (bytes < 1024) return bytes + " B";
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " KB";
    return (bytes / (1024 * 1024)).toFixed(1) + " MB";
  }

  function handleFiles(fileList: FileList | null) {
    if (!fileList) return;
    const newFiles = Array.from(fileList).map((f) => ({
      name: f.name,
      size: formatSize(f.size),
      status: (f.name.endsWith(".csv") || f.name.endsWith(".json") || f.name.endsWith(".xlsx") ? "success" : "error") as "success" | "error",
    }));
    setFiles((prev) => [...prev, ...newFiles]);
  }

  return (
    <div className="space-y-6">
      <div>
        <p className="text-xs font-semibold uppercase tracking-widest text-blue-600">Data / Upload</p>
        <h1 className="mt-1 text-2xl font-extrabold tracking-tight sm:text-3xl">Upload Your Data</h1>
        <p className="mt-2 text-sm text-slate-500 max-w-2xl">Import CSV, JSON, or Excel files to auto-generate dashboards and cost analysis.</p>
      </div>

      {/* Drop zone */}
      <div
        onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => { e.preventDefault(); setDragging(false); handleFiles(e.dataTransfer.files); }}
        onClick={() => inputRef.current?.click()}
        className={`cursor-pointer rounded-xl border-2 border-dashed p-12 text-center transition-colors ${dragging ? "border-blue-400 bg-blue-50 dark:bg-blue-950/20" : "border-slate-200 bg-white hover:border-blue-300 dark:border-slate-700 dark:bg-slate-950"}`}
      >
        <input ref={inputRef} type="file" multiple accept=".csv,.json,.xlsx,.xls" className="hidden" onChange={(e) => handleFiles(e.target.files)} />
        <Upload className="mx-auto size-10 text-slate-300 dark:text-slate-600 mb-4" />
        <p className="text-sm font-semibold text-slate-700 dark:text-slate-300">Drop files here or click to browse</p>
        <p className="text-xs text-slate-400 mt-1">Supports CSV, JSON, XLSX (max 50MB)</p>
      </div>

      {/* File list */}
      {files.length > 0 && (
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-950">
          <h2 className="text-lg font-bold mb-4">Uploaded Files</h2>
          <div className="space-y-2">
            {files.map((f, i) => (
              <div key={i} className="flex items-center justify-between rounded-lg border border-slate-100 p-3 dark:border-slate-800">
                <div className="flex items-center gap-3">
                  <FileSpreadsheet className="size-5 text-blue-500" />
                  <div>
                    <p className="text-sm font-medium">{f.name}</p>
                    <p className="text-xs text-slate-400">{f.size}</p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  {f.status === "success" ? (
                    <span className="flex items-center gap-1 rounded-md bg-emerald-100 px-2 py-0.5 text-xs font-semibold text-emerald-700 dark:bg-emerald-900/40 dark:text-emerald-300"><CheckCircle className="size-3" />Ready</span>
                  ) : (
                    <span className="flex items-center gap-1 rounded-md bg-red-100 px-2 py-0.5 text-xs font-semibold text-red-700 dark:bg-red-900/40 dark:text-red-300"><AlertTriangle className="size-3" />Unsupported</span>
                  )}
                  <button onClick={() => setFiles(files.filter((_, j) => j !== i))} className="rounded-md p-1 text-slate-400 hover:text-red-500"><X className="size-4" /></button>
                </div>
              </div>
            ))}
          </div>
          <button className="mt-4 rounded-lg bg-blue-600 px-6 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 transition-colors">Process & Generate Dashboard</button>
        </div>
      )}
    </div>
  );
}
