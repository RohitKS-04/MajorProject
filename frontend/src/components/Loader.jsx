export default function Loader() {
  return (
    <div className="flex flex-col items-center justify-center gap-4 py-12">
      <div className="w-12 h-12 border-4 border-slate-300 border-t-sky-600 rounded-full animate-spin" />
      <p className="text-slate-600 text-sm">Processing audio…</p>
    </div>
  );
}
